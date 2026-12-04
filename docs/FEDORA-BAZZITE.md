# Fedora and Bazzite installation

- The RPM installs `omarchy-launch-screensaver` in `/usr/bin`. The binary includes the default text from `assets/screensaver.txt`. To customize it, use `--input PATH` or put your text in `~/.config/omarchy/branding/screensaver.txt`.
- The overlay needs the host Wayland compositor to advertise `zwlr_layer_shell_v1` (wlr-layer-shell). Distrobox uses the host session and has the same compositor requirement. Run the overlay as your desktop user. Idle activation and screen locking are handled by the desktop session.

## Fedora RPM

- From the repository checkout, install the build tools on Fedora or inside a Fedora Distrobox. Use a current Fedora release with Rust 2024 edition support and a toolchain recent enough for the locked crates.

  ```bash
  sudo dnf install rpm-build cargo rust gcc git pkgconf-pkg-config libxkbcommon-devel
  ```

- Prepare the release archive and vendor the exact dependencies in its `Cargo.lock`. The checkout needs the upstream tag shown below. Vendoring needs network access to crates.io and GitHub for `ttfx`. The generated Cargo config belongs in the archive with the vendor directory so the RPM build can run offline.

  ```bash
  version=1.3.1
  topdir="$HOME/rpmbuild"
  (
    set -e
    stage=$(mktemp -d)
    trap 'rm -rf -- "$stage"' EXIT
    mkdir -p "$topdir/SOURCES"
    git archive --format=tar.gz --prefix="omarchy-screensaver-$version/" \
      -o "$topdir/SOURCES/omarchy-screensaver-$version.tar.gz" "v$version"
    tar -xf "$topdir/SOURCES/omarchy-screensaver-$version.tar.gz" -C "$stage"
    cd "$stage/omarchy-screensaver-$version"
    mkdir -p .cargo
    cargo vendor --locked --versioned-dirs vendor > .cargo/config.toml
    tar -czf "$topdir/SOURCES/omarchy-screensaver-$version-vendor.tar.gz" \
      .cargo/config.toml vendor
  )
  ```

- After vendoring succeeds, use the same shell to build the binary and source RPMs. The build runs the Rust tests without a compositor. Install the binary RPM in the same Fedora environment where you built it. [Fedora RPM spec](../packaging/fedora/omarchy-screensaver.spec)

  ```bash
  rpmbuild --define "_topdir $topdir" -ba packaging/fedora/omarchy-screensaver.spec
  arch=$(rpm --eval '%{_arch}')
  dist=$(rpm --eval '%{?dist}')
  sudo dnf install "$topdir/RPMS/$arch/omarchy-screensaver-$version-1$dist.$arch.rpm"
  ```

- Remove the RPM with `sudo dnf remove omarchy-screensaver` in the Fedora environment where you installed it.
- When updating the spec to a new release, regenerate the vendor archive from that release's lockfile and review the bundled crate licenses for the RPM's `License` field.

## Bazzite with Distrobox

- From the Bazzite host, create a Fedora container matching the host's Fedora major version. Keep the checkout under your shared home directory. [Bazzite container documentation](https://docs.bazzite.gg/Installing_and_Managing_Software/Containers/)

  ```bash
  fedora=$(rpm -E '%fedora')
  distrobox create --name omarchy-fedora --image "registry.fedoraproject.org/fedora:$fedora"
  distrobox enter omarchy-fedora
  ```

- Inside the container, change to the checkout and follow the Fedora RPM steps above. Back in a terminal in the host Wayland session, launch the installed command through Distrobox.

  ```bash
  distrobox enter omarchy-fedora -- omarchy-launch-screensaver force
  ```

## Bazzite user-local binary

- For a direct host command, build in the same Fedora Distrobox. Inside the container, run these commands from the checkout. The shared home puts the installed binary in the host's `~/.local/bin`.

  ```bash
  sudo dnf install cargo rust gcc pkgconf-pkg-config libxkbcommon-devel
  cargo build --release --locked --target-dir build/rust
  install -Dm755 build/rust/release/omarchy-launch-screensaver \
    "$HOME/.local/bin/omarchy-launch-screensaver"
  ```

- Back on Bazzite, check the host libraries and font, then launch from your Wayland session. If `ldd` reports missing libraries or an incompatible glibc version, use the container launch above. The binary needs a matching `libxkbcommon` at runtime, plus `fc-match` and a readable monospace font for font fallback.

  ```bash
  ldd "$HOME/.local/bin/omarchy-launch-screensaver"
  fc-match monospace
  "$HOME/.local/bin/omarchy-launch-screensaver" force
  ```

- Remove the user-local installation with `rm ~/.local/bin/omarchy-launch-screensaver`.

## Smoke test

- Run the command below where the binary is installed. For the user-local install, use its full path if `~/.local/bin` is outside your `PATH`. Expect a summary beginning with `frames=3 cells=80x24`. A successful headless run checks animation rendering. To verify Wayland separately, launch with `force` from your desktop and dismiss the overlay with a key press.

  ```bash
  omarchy-launch-screensaver --headless --frames 3 --cols 80 --rows 24 --seed 1
  ```
