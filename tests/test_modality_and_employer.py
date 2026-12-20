from __future__ import annotations

from pathlib import Path

from vagascore.sources import employer_page, modality


def test_modality_detection_and_negation() -> None:
    assert modality.detect_modality("Desenvolvedor Python - 100% Remoto") == "remoto"
    assert modality.detect_modality("Modelo híbrido (2x presencial / home office)") == "hibrido"
    assert modality.detect_modality("Trabalho presencial em Curitiba") == "presencial"
    assert modality.modality_from_description("Entrevistas presenciais. Vaga 100% remota.") == "remoto"
    assert modality.modality_from_description("Incompatível com teletrabalho. Atuação presencial.") == "presencial"


def test_fill_modality_overrides_unreliable_automatic_remote() -> None:
    job = {
        "source": "Indeed BR",
        "title": "Dev Jr",
        "modality": "remoto",
        "description": "Modalidade de trabalho: Presencial em São Paulo.",
    }
    settled = modality.fill_modality(job)
    assert settled["modality"] == "presencial"
    assert settled["modality_stated"] == "remoto"
    assert settled["modality_from_text"] is True


def test_employer_page_fail_closed_date_promotion(tmp_path: Path) -> None:
    assert employer_page.is_trusted_date_host("empresa.gupy.io", "Acme") is True
    assert employer_page.is_trusted_date_host("careers.acme.com.br", "Acme Tecnologia") is True
    assert employer_page.is_trusted_date_host("indeed.com", "Acme") is False
    assert employer_page.is_trusted_date_host("randomblog.example", "Acme") is False

    html = (
        '<html><script type="application/ld+json">'
        '{"@type":"JobPosting","datePosted":"2026-12-10","validThrough":"2026-12-30","identifier":{"value":"REQ-42"}}'
        '</script></html>'
    )
    meta_trusted = employer_page.read_page_metadata(html, "https://acme.gupy.io/job/123", "Dev Python", company="Acme")
    assert meta_trusted["date_confidence"] == "medium"
    assert meta_trusted["valid_through"] == "2026-12-30"
    assert meta_trusted["requisition_id"] == "REQ-42"

    meta_untrusted = employer_page.read_page_metadata(html, "https://reposter.example/job/1", "Dev Python", company="Acme")
    assert meta_untrusted["date_confidence"] == "low"
    assert meta_untrusted["date_basis"] == "third_party_jsonld"


def test_employer_url_blocks_ssrf_targets() -> None:
    blocked = (
        "http://127.0.0.1/admin",
        "http://169.254.169.254/latest/meta-data/",
        "http://localhost:7433/",
        "http://10.0.0.1/internal",
        "http://[::1]/",
        "javascript:alert(1)",
    )
    for url in blocked:
        assert employer_page.is_employer_url(url) is False, f"expected blocked URL: {url}"
    assert employer_page.is_employer_url("https://empresa.gupy.io/job/123") is True
