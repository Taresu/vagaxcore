/* Native Windows console launcher for VagaXcore.
 *
 * Keeps VagaXcore attached to a single console window, avoids batch script
 * antivirus heuristics, supports both flat-root and app/ layouts, and handles
 * in-place update handoff (exit code 75) and server reload (exit code 76).
 *
 * Build (MSVC):
 *   rc.exe /nologo /fo vagaxcore.res vagaxcore.rc
 *   cl.exe /nologo /O2 /W4 /DUNICODE /D_UNICODE vagaxcore_launcher.c vagaxcore.res /Fe:VagaXcore.exe /link /SUBSYSTEM:CONSOLE
 *
 * Build (MinGW-w64):
 *   windres vagaxcore.rc -O coff -o vagaxcore.res
 *   gcc -municode -O2 -Wall -Wextra vagaxcore_launcher.c vagaxcore.res -o VagaXcore.exe
 */

#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif

#include <windows.h>

#include <stdio.h>
#include <stdlib.h>
#include <wchar.h>

#define VX_MAX_PATH_BUF 4096
#define VX_MAX_CMD_BUF  32768
#define VX_UPDATE_EXIT_CODE 75
#define VX_RELOAD_EXIT_CODE 76
#define VX_STATUS_CONTROL_C_EXIT 0xC000013AU

static void copy_wstr(wchar_t *dst, size_t dst_cap, const wchar_t *src) {
    if (dst_cap == 0) {
        return;
    }
    size_t len = wcslen(src);
    if (len >= dst_cap) {
        len = dst_cap - 1;
    }
    wmemcpy(dst, src, len);
    dst[len] = L'\0';
}

static int append_wstr(wchar_t *dst, size_t dst_cap, const wchar_t *src) {
    size_t cur = wcslen(dst);
    size_t add = wcslen(src);
    if (cur + add >= dst_cap) {
        return 0;
    }
    wmemcpy(dst + cur, src, add);
    dst[cur + add] = L'\0';
    return 1;
}

static int append_quoted_arg(wchar_t *cmd, size_t cmd_cap, const wchar_t *arg) {
    if (cmd[0] != L'\0' && !append_wstr(cmd, cmd_cap, L" ")) {
        return 0;
    }

    int needs_quotes = (arg[0] == L'\0');
    for (const wchar_t *p = arg; *p != L'\0'; ++p) {
        if (*p == L' ' || *p == L'\t' || *p == L'"') {
            needs_quotes = 1;
            break;
        }
    }

    if (!needs_quotes) {
        return append_wstr(cmd, cmd_cap, arg);
    }

    if (!append_wstr(cmd, cmd_cap, L"\"")) {
        return 0;
    }

    size_t backslashes = 0;
    for (const wchar_t *p = arg; *p != L'\0'; ++p) {
        if (*p == L'\\') {
            ++backslashes;
        } else if (*p == L'"') {
            for (size_t i = 0; i < backslashes * 2 + 1; ++i) {
                if (!append_wstr(cmd, cmd_cap, L"\\")) {
                    return 0;
                }
            }
            if (!append_wstr(cmd, cmd_cap, L"\"")) {
                return 0;
            }
            backslashes = 0;
        } else {
            for (size_t i = 0; i < backslashes; ++i) {
                if (!append_wstr(cmd, cmd_cap, L"\\")) {
                    return 0;
                }
            }
            backslashes = 0;
            wchar_t ch[2] = {*p, L'\0'};
            if (!append_wstr(cmd, cmd_cap, ch)) {
                return 0;
            }
        }
    }

    for (size_t i = 0; i < backslashes * 2; ++i) {
        if (!append_wstr(cmd, cmd_cap, L"\\")) {
            return 0;
        }
    }

    return append_wstr(cmd, cmd_cap, L"\"");
}

static int file_exists(const wchar_t *path) {
    DWORD attrs = GetFileAttributesW(path);
    return attrs != INVALID_FILE_ATTRIBUTES && (attrs & FILE_ATTRIBUTE_DIRECTORY) == 0;
}

static int join_path(wchar_t *out, size_t out_cap, const wchar_t *base, const wchar_t *rel) {
    copy_wstr(out, out_cap, base);
    size_t len = wcslen(out);
    if (len > 0 && out[len - 1] != L'\\' && out[len - 1] != L'/') {
        if (!append_wstr(out, out_cap, L"\\")) {
            return 0;
        }
    }
    return append_wstr(out, out_cap, rel);
}

static int get_exe_dir(wchar_t *out, size_t out_cap) {
    DWORD len = GetModuleFileNameW(NULL, out, (DWORD)out_cap);
    if (len == 0 || len >= out_cap) {
        return 0;
    }
    wchar_t *last_sep = wcsrchr(out, L'\\');
    wchar_t *last_slash = wcsrchr(out, L'/');
    if (last_slash && (!last_sep || last_slash > last_sep)) {
        last_sep = last_slash;
    }
    if (!last_sep) {
        return 0;
    }
    /* Keep the trailing backslash for drive roots like C:\. */
    if (last_sep == out + 2 && out[1] == L':') {
        last_sep[1] = L'\0';
    } else {
        *last_sep = L'\0';
    }
    return 1;
}

static int get_env_var(const wchar_t *name, wchar_t *out, size_t out_cap) {
    DWORD len = GetEnvironmentVariableW(name, out, (DWORD)out_cap);
    return len > 0 && len < out_cap;
}

static int find_uv(const wchar_t *root_dir, wchar_t *out, size_t out_cap) {
    wchar_t candidate[VX_MAX_PATH_BUF];
    wchar_t env_val[VX_MAX_PATH_BUF];

    /* 1. Bundled signed uv.exe inside the installer layout. */
    if (join_path(candidate, VX_MAX_PATH_BUF, root_dir, L"tools\\uv.exe") && file_exists(candidate)) {
        copy_wstr(out, out_cap, candidate);
        return 1;
    }

    /* 2. PATH lookup. */
    DWORD found = SearchPathW(NULL, L"uv.exe", NULL, (DWORD)out_cap, out, NULL);
    if (found > 0 && found < out_cap && file_exists(out)) {
        return 1;
    }

    /* 3. Standalone user install (~/.local/bin/uv.exe). */
    if (get_env_var(L"USERPROFILE", env_val, VX_MAX_PATH_BUF)) {
        if (join_path(candidate, VX_MAX_PATH_BUF, env_val, L".local\\bin\\uv.exe") && file_exists(candidate)) {
            copy_wstr(out, out_cap, candidate);
            return 1;
        }
    }

    /* 4. WinGet package directory (exact path used by astral-sh.uv). */
    if (get_env_var(L"LOCALAPPDATA", env_val, VX_MAX_PATH_BUF)) {
        if (join_path(
                candidate,
                VX_MAX_PATH_BUF,
                env_val,
                L"Microsoft\\WinGet\\Packages\\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\\uv.exe"
            ) &&
            file_exists(candidate)) {
            copy_wstr(out, out_cap, candidate);
            return 1;
        }

        /* 5. WinGet Links shim directory. */
        if (join_path(candidate, VX_MAX_PATH_BUF, env_val, L"Microsoft\\WinGet\\Links\\uv.exe") &&
            file_exists(candidate)) {
            copy_wstr(out, out_cap, candidate);
            return 1;
        }
    }

    /* 6. Cargo bin directory (~/.cargo/bin/uv.exe). */
    if (get_env_var(L"USERPROFILE", env_val, VX_MAX_PATH_BUF)) {
        if (join_path(candidate, VX_MAX_PATH_BUF, env_val, L".cargo\\bin\\uv.exe") && file_exists(candidate)) {
            copy_wstr(out, out_cap, candidate);
            return 1;
        }
    }

    return 0;
}

static BOOL WINAPI console_ctrl_handler(DWORD ctrl_type) {
    /* Let the child process handle Ctrl+C and terminate cleanly while we wait for it. */
    if (ctrl_type == CTRL_C_EVENT) {
        return TRUE;
    }
    return FALSE;
}

static void wait_for_enter(void) {
    fwprintf(stdout, L"\nPressione Enter para fechar...");
    fflush(stdout);
    (void)fgetwc(stdin);
}

static int run_process(wchar_t *cmd_line, const wchar_t *cwd, DWORD *exit_code) {
    STARTUPINFOW si;
    PROCESS_INFORMATION pi;
    ZeroMemory(&si, sizeof(si));
    ZeroMemory(&pi, sizeof(pi));
    si.cb = sizeof(si);

    /* Never pass DETACHED_PROCESS or CREATE_NEW_PROCESS_GROUP so the child stays attached. */
    if (!CreateProcessW(NULL, cmd_line, NULL, NULL, FALSE, 0, NULL, cwd, &si, &pi)) {
        fwprintf(stderr, L"Erro ao iniciar processo (codigo Windows %lu).\n", GetLastError());
        return 0;
    }

    WaitForSingleObject(pi.hProcess, INFINITE);
    BOOL got_code = GetExitCodeProcess(pi.hProcess, exit_code);
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    if (!got_code) {
        fwprintf(stderr, L"Nao foi possivel ler o codigo de saida (codigo Windows %lu).\n", GetLastError());
        return 0;
    }
    return 1;
}

static int run_update_handoff(const wchar_t *handoff_path, const wchar_t *cwd) {
    HANDLE file = CreateFileW(
        handoff_path,
        GENERIC_READ,
        FILE_SHARE_READ,
        NULL,
        OPEN_EXISTING,
        FILE_ATTRIBUTE_NORMAL,
        NULL
    );
    if (file == INVALID_HANDLE_VALUE) {
        fwprintf(stderr, L"Erro: arquivo de atualizacao nao encontrado (%ls).\n", handoff_path);
        return 0;
    }

    char utf8_buf[VX_MAX_PATH_BUF * 3];
    DWORD bytes_read = 0;
    BOOL ok = ReadFile(file, utf8_buf, (DWORD)(sizeof(utf8_buf) - 1), &bytes_read, NULL);
    CloseHandle(file);
    if (!ok || bytes_read == 0) {
        fwprintf(stderr, L"Erro: nao foi possivel ler o arquivo de atualizacao.\n");
        return 0;
    }
    utf8_buf[bytes_read] = '\0';

    /* Strip UTF-8 BOM if present. */
    const char *text = utf8_buf;
    if (bytes_read >= 3 && (unsigned char)text[0] == 0xEF && (unsigned char)text[1] == 0xBB &&
        (unsigned char)text[2] == 0xBF) {
        text += 3;
    }

    wchar_t wide_buf[VX_MAX_PATH_BUF * 3];
    int wlen = MultiByteToWideChar(CP_UTF8, 0, text, -1, wide_buf, (int)(sizeof(wide_buf) / sizeof(wide_buf[0])));
    if (wlen <= 0) {
        fwprintf(stderr, L"Erro: conteudo invalido no arquivo de atualizacao.\n");
        return 0;
    }

    /* Take first line only and strip trailing CR/LF/whitespace. */
    for (wchar_t *p = wide_buf; *p != L'\0'; ++p) {
        if (*p == L'\r' || *p == L'\n') {
            *p = L'\0';
            break;
        }
    }

    wchar_t *sep1 = wcschr(wide_buf, L'|');
    wchar_t *sep2 = sep1 ? wcschr(sep1 + 1, L'|') : NULL;
    if (!sep1 || !sep2) {
        fwprintf(stderr, L"Erro: formato inesperado no arquivo de atualizacao.\n");
        return 0;
    }
    *sep1 = L'\0';
    *sep2 = L'\0';
    const wchar_t *py_path = wide_buf;
    const wchar_t *script_path = sep1 + 1;
    const wchar_t *job_path = sep2 + 1;
    if (py_path[0] == L'\0' || script_path[0] == L'\0' || job_path[0] == L'\0') {
        fwprintf(stderr, L"Erro: caminhos vazios no arquivo de atualizacao.\n");
        return 0;
    }

    wchar_t cmd_line[VX_MAX_CMD_BUF];
    cmd_line[0] = L'\0';
    if (!append_quoted_arg(cmd_line, VX_MAX_CMD_BUF, py_path) ||
        !append_quoted_arg(cmd_line, VX_MAX_CMD_BUF, L"-I") ||
        !append_quoted_arg(cmd_line, VX_MAX_CMD_BUF, script_path) ||
        !append_quoted_arg(cmd_line, VX_MAX_CMD_BUF, job_path)) {
        fwprintf(stderr, L"Erro: comando de atualizacao excedeu o limite.\n");
        return 0;
    }

    DWORD code = 0;
    if (!run_process(cmd_line, cwd, &code)) {
        return 0;
    }
    if (code != 0) {
        fwprintf(stderr, L"Aviso: o assistente de atualizacao saiu com codigo %lu.\n", code);
    }
    return 1;
}

int wmain(int argc, wchar_t **argv) {
    SetConsoleOutputCP(CP_UTF8);
    SetConsoleCP(CP_UTF8);
    SetConsoleTitleW(L"VagaXcore");
    SetConsoleCtrlHandler(console_ctrl_handler, TRUE);

    wchar_t root_dir[VX_MAX_PATH_BUF];
    if (!get_exe_dir(root_dir, VX_MAX_PATH_BUF)) {
        fwprintf(stderr, L"Erro: nao foi possivel determinar a pasta do VagaXcore.\n");
        wait_for_enter();
        return 1;
    }
    SetCurrentDirectoryW(root_dir);

    /* Detect app/ layout vs flat-root layout. */
    wchar_t project_dir[VX_MAX_PATH_BUF];
    wchar_t app_pyproject[VX_MAX_PATH_BUF];
    if (join_path(project_dir, VX_MAX_PATH_BUF, root_dir, L"app") &&
        join_path(app_pyproject, VX_MAX_PATH_BUF, project_dir, L"pyproject.toml") && file_exists(app_pyproject)) {
        /* app/ layout */
    } else {
        copy_wstr(project_dir, VX_MAX_PATH_BUF, root_dir);
    }

    wchar_t uv_path[VX_MAX_PATH_BUF];
    wchar_t venv_python[VX_MAX_PATH_BUF];
    int has_uv = find_uv(root_dir, uv_path, VX_MAX_PATH_BUF);
    int has_venv_py = join_path(venv_python, VX_MAX_PATH_BUF, project_dir, L".venv\\Scripts\\python.exe") &&
                      file_exists(venv_python);

    fwprintf(stdout, L"==================================================\n");
    fwprintf(stdout, L"  VagaXcore - Servidor local (Windows)\n");
    fwprintf(stdout, L"==================================================\n\n");
    fflush(stdout);

    if (has_uv) {
        fwprintf(stdout, L"[1/2] Preparando o ambiente local...\n");
        fflush(stdout);
        wchar_t sync_cmd[VX_MAX_CMD_BUF];
        sync_cmd[0] = L'\0';
        if (!append_quoted_arg(sync_cmd, VX_MAX_CMD_BUF, uv_path) ||
            !append_quoted_arg(sync_cmd, VX_MAX_CMD_BUF, L"sync") ||
            !append_quoted_arg(sync_cmd, VX_MAX_CMD_BUF, L"--inexact") ||
            !append_quoted_arg(sync_cmd, VX_MAX_CMD_BUF, L"--frozen") ||
            !append_quoted_arg(sync_cmd, VX_MAX_CMD_BUF, L"--project") ||
            !append_quoted_arg(sync_cmd, VX_MAX_CMD_BUF, project_dir)) {
            fwprintf(stderr, L"Erro: comando de sincronizacao excedeu o limite.\n");
            wait_for_enter();
            return 1;
        }
        DWORD sync_code = 0;
        if (!run_process(sync_cmd, root_dir, &sync_code) || sync_code != 0) {
            fwprintf(stderr, L"\nNao foi possivel preparar o ambiente local (codigo %lu).\n", sync_code);
            wait_for_enter();
            return 1;
        }
    } else if (!has_venv_py) {
        fwprintf(stderr, L"uv nao encontrado e nenhum ambiente .venv esta pronto.\n\n");
        fwprintf(stderr, L"Para instalar o uv (recomendado), abra o PowerShell e execute:\n");
        fwprintf(stderr, L"  winget install --id=astral-sh.uv -e\n\n");
        fwprintf(stderr, L"Ou instale o Python 3.12+ e crie o ambiente manualmente em:\n");
        fwprintf(stderr, L"  %ls\n", project_dir);
        wait_for_enter();
        return 1;
    }

    wchar_t update_file[VX_MAX_PATH_BUF];
    if (!join_path(update_file, VX_MAX_PATH_BUF, root_dir, L".update\\handoff.txt")) {
        fwprintf(stderr, L"Erro: caminho de atualizacao excedeu o limite.\n");
        wait_for_enter();
        return 1;
    }

    wchar_t no_browser[64];
    if (!get_env_var(L"VAGAXCORE_NO_BROWSER", no_browser, 64)) {
        SetEnvironmentVariableW(L"VAGAXCORE_OPEN_BROWSER", L"1");
    }
    SetEnvironmentVariableW(L"VAGAXCORE_UPDATE_FILE", update_file);
    SetEnvironmentVariableW(L"VAGAXCORE_RELOAD_EXIT_CODE", L"76");

    fwprintf(stdout, L"[2/2] Abrindo o VagaXcore. O navegador abre quando ele estiver pronto.\n");
    fwprintf(stdout, L"Mantenha esta janela aberta enquanto usar o navegador.\n");
    fwprintf(stdout, L"Para encerrar, aperte Ctrl+C ou feche esta janela.\n\n");
    fflush(stdout);

    for (;;) {
        wchar_t serve_cmd[VX_MAX_CMD_BUF];
        serve_cmd[0] = L'\0';
        int ok = 1;
        if (has_uv) {
            ok = append_quoted_arg(serve_cmd, VX_MAX_CMD_BUF, uv_path) &&
                 append_quoted_arg(serve_cmd, VX_MAX_CMD_BUF, L"run") &&
                 append_quoted_arg(serve_cmd, VX_MAX_CMD_BUF, L"--no-sync") &&
                 append_quoted_arg(serve_cmd, VX_MAX_CMD_BUF, L"--project") &&
                 append_quoted_arg(serve_cmd, VX_MAX_CMD_BUF, project_dir) &&
                 append_quoted_arg(serve_cmd, VX_MAX_CMD_BUF, L"python");
        } else {
            ok = append_quoted_arg(serve_cmd, VX_MAX_CMD_BUF, venv_python);
        }
        ok = ok && append_quoted_arg(serve_cmd, VX_MAX_CMD_BUF, L"-m") &&
             append_quoted_arg(serve_cmd, VX_MAX_CMD_BUF, L"vagaxcore.cli") &&
             append_quoted_arg(serve_cmd, VX_MAX_CMD_BUF, L"serve");

        for (int i = 1; i < argc && ok; ++i) {
            ok = append_quoted_arg(serve_cmd, VX_MAX_CMD_BUF, argv[i]);
        }
        if (!ok) {
            fwprintf(stderr, L"Erro: linha de comando excedeu o limite.\n");
            wait_for_enter();
            return 1;
        }

        DWORD exit_code = 0;
        if (!run_process(serve_cmd, root_dir, &exit_code)) {
            wait_for_enter();
            return 1;
        }

        if (exit_code == VX_UPDATE_EXIT_CODE) {
            SetEnvironmentVariableW(L"VAGAXCORE_OPEN_BROWSER", NULL);
            if (!run_update_handoff(update_file, root_dir)) {
                wait_for_enter();
                return 1;
            }
            continue;
        }

        if (exit_code == VX_RELOAD_EXIT_CODE) {
            SetEnvironmentVariableW(L"VAGAXCORE_OPEN_BROWSER", NULL);
            continue;
        }

        if (exit_code == 0 || exit_code == VX_STATUS_CONTROL_C_EXIT) {
            return 0;
        }

        fwprintf(stderr, L"\nO VagaXcore encerrou com erro (codigo %lu).\n", exit_code);
        wait_for_enter();
        return 1;
    }
}
