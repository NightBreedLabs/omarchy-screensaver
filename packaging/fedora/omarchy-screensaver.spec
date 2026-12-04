Name:           omarchy-screensaver
Version:        1.3.1
Release:        1%{?dist}
Summary:        Animated text screensaver for Wayland
# Upstream and bundled Rust crates. See docs/FEDORA-BAZZITE.md for vendoring.
License:        MIT AND Apache-2.0 AND Unicode-3.0
URL:            https://github.com/omacom/omarchy-screensaver
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
Source1:        %{name}-%{version}-vendor.tar.gz

BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  gcc
BuildRequires:  pkgconfig(xkbcommon)
Requires:       fontconfig
Recommends:     dejavu-sans-mono-fonts

%description
Omarchy Screensaver animates branding text in a fullscreen overlay on each
output of a Wayland compositor with wlr-layer-shell support. Launch it with
omarchy-launch-screensaver.

%prep
%autosetup -a 1

%build
# Let RPM handle stripping and debuginfo for the release binary.
export CARGO_PROFILE_RELEASE_STRIP=false
export CARGO_PROFILE_RELEASE_DEBUG=2
export CARGO_TARGET_DIR=target
cargo build --release --frozen %{?_smp_mflags}

%install
install -Dpm 0755 target/release/omarchy-launch-screensaver \
    %{buildroot}%{_bindir}/omarchy-launch-screensaver
# Keep each vendored crate's notices in its own directory.
find vendor -type f \( -iname 'license*' -o -iname 'copying*' -o -iname 'notice*' \) \
    -exec install -Dpm 0644 '{}' '%{buildroot}%{_licensedir}/%{name}/{}' \;

%check
export CARGO_TARGET_DIR=target
cargo test --frozen %{?_smp_mflags}

%files
%license LICENSE
%license %{_licensedir}/%{name}/vendor/
%doc README.md
%{_bindir}/omarchy-launch-screensaver
