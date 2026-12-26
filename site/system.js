export const DOWNLOAD_ASSETS = Object.freeze({
  windows: 'vagaxcore-windows.zip',
  mac: 'vagaxcore-macos.zip',
  linux: 'vagaxcore-linux.zip',
});

// Which install steps and download to show first. Returns null when unsure, so the visitor chooses.
export function detectSystem({ userAgent = '', maxTouchPoints = 0, userAgentData = null } = {}) {
  if (userAgentData) {
    if (userAgentData.mobile === true) return 'phone';
    const platform = String(userAgentData.platform || '');
    if (/Android|iOS/i.test(platform)) return 'phone';
    if (/Windows/i.test(platform)) return 'windows';
    if (/macOS/i.test(platform)) return maxTouchPoints > 1 ? 'phone' : 'mac';
    if (/Linux|Chrome OS/i.test(platform)) return 'linux';
  }
  if (/Android|iPhone|iPad|iPod|Mobile/i.test(userAgent)) return 'phone';
  if (/Windows/i.test(userAgent)) return 'windows';
  // iPadOS introduces itself as a Mac.
  if (/Macintosh/i.test(userAgent)) return maxTouchPoints > 1 ? 'phone' : 'mac';
  if (/Linux|X11/i.test(userAgent)) return 'linux';
  return null;
}

export function downloadAsset(system) {
  return DOWNLOAD_ASSETS[system] || 'vagaxcore.zip';
}
