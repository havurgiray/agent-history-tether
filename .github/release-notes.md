### Downloads

| file | for |
|---|---|
| `aht-<version>-macos-universal.zip` | macOS 13+, Apple Silicon and Intel (`aht.app`: menu bar tray + core + watcher + badge tool) |
| `aht-setup-<version>-windows-x64.exe` | **Windows 11 on x64: the installer** (for you only, no admin prompt; Start menu entry, Settings > Apps to remove it) |
| `aht-setup-<version>-windows-arm64.exe` | Windows 11 on ARM: the installer (native build) |
| `aht-<version>-windows-x64.zip` | Windows 11 on x64 without installing (`aht.exe`, `aht-tray.exe` and their `_internal` folder; run `aht install`) |
| `aht-<version>-windows-arm64.zip` | the same for Windows 11 on ARM |
| `SHA256SUMS.txt` | checksums of the above |

Package managers: `brew install --cask havurgiray/tap/aht` (macOS), `winget install havurgiray.aht` (Windows, the zip above, then `aht install`), `scoop install aht` (Windows, after adding the `havurgiray/scoop-bucket` bucket). Linux installs from the checkout (`linux/install.sh`).

### In short

- **Delete a session from Search (Mac, Windows and Linux).** Each result of a Claude Code, Kimi Code or Codex session on this computer has **Delete…**. The session's conversation and the files that are only its own go to the Trash (on Windows the Recycle Bin), where you can put them back. The question says how many backups hold it, with a box: **Also take it out of the backups, for good**. Left unticked, the backups keep it and Search shows it as "deleted — in a backup". An open session is never deleted.
- **Take a deleted session out of the backups.** Delete… on a result marked "deleted — in a backup" takes it out of every backup that holds it, for good: no restore brings it back afterwards. The other sessions in those backups stay as they were, and its words leave the search index. Cancel is the default. From a terminal: `aht sessions --delete <session id>` shows what would go, `--backups` adds the backups, `--apply` does it.
- **A shortcut for Sessions in the Corner (Mac and Windows).** Settings → Sessions in the Corner records a key combination that shows or hides the list from anywhere. On a Mac, Settings names the macOS shortcut it clashes with (⌃⌥⇧⌘1 is *Switch to Desktop 1*, for example) and says that keys which do nothing there are taken by macOS or another app. On Windows a notice says when another program holds it.
- **Transparency for Sessions in the Corner (Mac and Windows),** from 0 % to 80 %, in the same place.
- **Save Workspace Now** is in the menu bar menu (Mac) and the tray menu (Windows), not only in the corner's right-click menu.

### Before you upgrade

- **Upgrading from a version before 0.17.0?** Read *Before you upgrade* in the [0.17.0 notes](https://github.com/havurgiray/agent-history-tether/releases/tag/v0.17.0) first (the Mac watcher asks for folder access once; backups move into the new store).
- **Taking a session out of the backups cannot be undone.** Moving it to the Trash can.
- **How this was tested:** the core with its test suite, the Mac app with its self-test and on a real Mac (the corner shortcut and transparency), aht's window for Windows and Linux in a browser against a test home folder (Delete… end to end). The corner shortcut and transparency were tried on Windows 11 on ARM; the Delete question and Save Workspace Now in the tray were not run on Windows, and Delete… was not clicked through in the Mac app. Tell us if something is off.
- With backups copied to another machine (`offsite_backup`), a session taken out of the backups here leaves the copy there at the next copy; the copies aht made there before rewriting a session file stay, and fetching backups from that machine brings those back.

### Privacy policy

- **Deleting a session** (only when you ask) moves its conversation and its own files to the Trash or Recycle Bin. **Taking it out of the backups** writes each snapshot that held it anew without it, removes the pieces only it used and its copies made before a rewrite, and takes its rows out of the search index, overwriting the space they took. A snapshot here that a session was taken out of replaces its copy on the machine the backups are copied to. PRIVACY.md says this in full.
- To name a clashing shortcut, the Mac app reads macOS's own keyboard shortcut settings (`com.apple.symbolichotkeys`); it changes nothing there.

### For contributors

- `delete_session(sid, agent=None, backups=False, apply=False)` in the core; `aht sessions --delete ID [--agent claude|kimi|codex] [--backups] [--apply] [--json]`. A snapshot's `.meta.json` counts `sessions_deleted`; `offsite_push` then replaces that snapshot there and cleans up its pieces.
- Settings: `corner_hotkey` ("" = none) and `corner_transparency` (0-80).
