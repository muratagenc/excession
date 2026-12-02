# Installing Excession

Created and owned by **Murat A. Genc** ([@muratagenc](https://github.com/muratagenc)).
Excession `0.1` requires only **Python 3.10+ standard library** (zero `pip` dependencies, [D-017](decisions.md)), or a standalone single-file binary from GitHub Releases (no Python needed).

---

## Choose an install method

| OS & CPU | Recommended (with Python 3.10+) | Universal Python package | Standalone binary (no Python needed) |
|---|---|---|---|
| **Linux x86_64** | `install.sh` | `pipx install` / `pip install` (`py3-none-any`) | `exc-v0.1.0-linux-x86_64.tar.gz` |
| **Linux ARM64 (aarch64)** | `install.sh` | `pipx install` / `pip install` (`py3-none-any`) | `exc-v0.1.0-linux-arm64.tar.gz` |
| **macOS Apple Silicon (ARM64)** | `install.sh` | `pipx install` / `pip install` (`py3-none-any`) | `exc-v0.1.0-macos-arm64.tar.gz` |
| **macOS Intel (x86_64)** | `install.sh` | `pipx install` / `pip install` (`py3-none-any`) | `exc-v0.1.0-macos-x86_64.tar.gz` |
| **Windows 10/11 x64** | `install.ps1` | `pipx install` / `pip install` (`py3-none-any`) | `exc-v0.1.0-windows-x64.zip` |
| **Windows 10/11 ARM64** | `install.ps1` | `pipx install` / `pip install` (`py3-none-any`) | `exc-v0.1.0-windows-arm64.zip` *(wheel fallback if absent)* |
| **Other CPUs (RISC-V, ppc64le, etc.)** | `install.sh` | `pipx install` / `pip install` (`py3-none-any`) | Use Python 3.10+ wheel |

---

## 1. Linux and macOS (x86_64, ARM64, or any CPU with Python 3.10+)

### One-line installer (no sudo required)

Installs to `~/.local/share/excession`, places `exc` in `~/.local/bin` (refuses to overwrite a non-Excession or `pipx`-managed `exc` unless `--force` is passed), and runs `exc hw`:

```sh
curl -fsSL https://raw.githubusercontent.com/muratagenc/excession/main/install.sh | sh
```

Or from a local git clone:

```sh
git clone https://github.com/muratagenc/excession.git
cd excession
./install.sh
```

If `~/.local/bin` is not already in your `PATH`, add it:

```sh
# bash / sh
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.profile

# zsh (macOS default)
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc

# fish
fish_add_path ~/.local/bin
```

---

## 2. Windows 10/11 (x64 and ARM64, no administrator rights required)

### PowerShell installer

Installs to `%LOCALAPPDATA%\excession`, creates `exc.cmd` in `%LOCALAPPDATA%\excession\bin` (no `.ps1` shim, so `exc` works in both PowerShell and CMD under Windows' default `ExecutionPolicy Restricted`; refuses to overwrite foreign launchers unless `-Force` is passed), adds that folder to your user `PATH`, and runs `exc hw`:

```powershell
irm https://raw.githubusercontent.com/muratagenc/excession/main/install.ps1 | iex
```

Or from a local git clone:

```powershell
git clone https://github.com/muratagenc/excession.git
cd excession
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

Open a new terminal window and verify:

```powershell
exc --version
exc hw
```

You can also run directly from a cloned repo without installing using `.\exc.cmd run examples\hello.exc`.

> **Note:** Both `install.sh` and `install.ps1` record the Python 3.10+ interpreter found at install time. If you later move or upgrade Python (for example after a macOS Xcode Command Line Tools update or Windows Python version change), re-run the installer to refresh the launcher.

---

## 3. Pure-Python wheel (`pipx` or `pip`, every OS and CPU)

Excession packages as a pure-Python `py3-none-any` wheel with zero third-party runtime dependencies:

```sh
# From a local checkout
pipx install .
# or with pip
python3 -m pip install --user .

# Or install a downloaded wheel from GitHub Releases
pipx install ./excession-0.1.0-py3-none-any.whl
```

---

## 4. Standalone binaries (no Python required)

Prebuilt single-file binaries are attached to every tagged release at:
`https://github.com/muratagenc/excession/releases`

> **Unsigned binary notice for `0.1`:**
> In `0.1`, standalone binaries are **not** code-signed or notarized (signing hooks are planned for `0.4`).
> Always verify `SHA256SUMS.txt` first (below), and expect the following OS prompts:
>
> - **macOS Gatekeeper:** macOS will display `"exc" cannot be opened because the developer cannot be verified` (or `Apple could not verify "exc" is free of malware`). After verifying the SHA-256 checksum, remove the quarantine attribute on the extracted binary:
>   ```sh
>   xattr -d com.apple.quarantine ./exc
>   ```
>   Or open **System Settings → Privacy & Security** and click **Allow Anyway**.
> - **Windows SmartScreen:** Windows will display `Windows protected your PC`. After verifying the SHA-256 checksum, click **More info → Run anyway**, or unblock the downloaded file in PowerShell:
>   ```powershell
>   Unblock-File .\exc.exe
>   ```

---

## 5. Verifying downloads with `SHA256SUMS.txt`

Download both the release archive and `SHA256SUMS.txt` into the same directory, then verify:

```sh
# Linux
sha256sum -c SHA256SUMS.txt --ignore-missing

# macOS
shasum -a 256 -c SHA256SUMS.txt --ignore-missing
```

```powershell
# Windows (PowerShell)
Get-FileHash .\exc-v0.1.0-windows-x64.zip -Algorithm SHA256
# Compare the printed Hash against the matching line in SHA256SUMS.txt
```

---

## 6. Hardware check (`exc hw`)

Both `install.sh` and `install.ps1` run `exc hw` automatically. You can re-run it at any time:

```sh
exc hw            # Plain-English summary + saves hw.json v1
exc hw --explain  # Shows which device each construct uses by version
exc hw --json     # Prints the hw.json v1 profile as JSON
```

`exc hw` detects OS, CPU architecture/model/cores/SIMD, RAM (including `unified_memory` on Apple Silicon / ARM64), GPUs (NVIDIA CUDA, AMD ROCm, Apple Metal, Intel, Windows WMI/registry), and NPUs/TPUs (`/dev/accel/accel*`, `/dev/accel*`, Coral `/dev/apex_*`, Apple Neural Engine, Intel/Qualcomm/AMD NPU) using only the Python standard library and optional local system tools (with a 2-second timeout; missing tools never fail).

- **Config path:** `~/.config/excession/hw.json` on Linux/macOS (`$XDG_CONFIG_HOME/excession/hw.json` if set), or `%APPDATA%\excession\hw.json` on Windows.
- **What `0.1` uses today:** single-core Python runtime plus this hardware report. Multi-core CPU `par` arrives in `0.1.1`, native C threads + SIMD in `0.3`, and GPU/TPU offload in `0.5` (Track A, [D-019](decisions.md)).

---

## 7. Uninstalling

- **Linux / macOS (`install.sh`):**
  ```sh
  ~/.local/share/excession/uninstall.sh          # Removes ~/.local/bin/exc and ~/.local/share/excession
  ~/.local/share/excession/uninstall.sh --purge  # Also removes ~/.config/excession/hw.json
  # (Or run ./uninstall.sh from a local clone.)
  ```
- **Windows (`install.ps1`):**
  ```powershell
  powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\excession\install.ps1" -Uninstall
  powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\excession\install.ps1" -Uninstall -Purge
  # (Or run .\install.ps1 -Uninstall from a local clone.)
  ```
- **`pipx` / `pip`:**
  ```sh
  pipx uninstall excession
  # or
  python3 -m pip uninstall excession
  ```
- **Standalone binary:** delete the extracted `exc` / `exc.exe` binary and folder.
