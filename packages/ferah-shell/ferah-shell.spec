%global uuid ferah-shell@ferah.dev
%global extdir %{_datadir}/gnome-shell/extensions/%{uuid}

Name:           ferah-shell
Version:        52.16
Release:        1%{?dist}
Summary:        GNOME Shell extension with a dock, clipboard history and capture tools

License:        GPL-3.0-only
URL:            https://github.com/corngoblin/ferah-shell

# Local source on purpose: the upstream repository is private, so COPR cannot
# clone it. The SRPM carries the tarball (cut with `git archive` from the tag) and
# every release is submitted as
#   copr-cli build monkeygold/Emporium ferah-shell-%%{version}-%%{release}.src.rpm
# When the repository opens, replace this with
#   Source0: %%{url}/archive/v%%{version}/%%{name}-%%{version}.tar.gz
# and wire the package as SCM with subdirectory packages/ferah-shell/.
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch

# The extension is TypeScript bundled by esbuild and sass through the repo's
# vendored Yarn 4 release; schemas need glib-compile-schemas and the shipped
# translations need msgfmt.
BuildRequires:  nodejs
BuildRequires:  gettext
BuildRequires:  glib2
# tests/unit/project/documentation.test.ts parses the justfile and asserts every
# documented recipe resolves, so the suite needs the binary that reads it.
BuildRequires:  just

# GI typelibs are not ELF sonames, so the automatic dependency generator cannot
# see them: St/Clutter/Shell/Meta and Gvc come from gnome-shell, the weather clock
# imports GWeather and the preferences window imports Adw.
Requires:       gnome-shell >= 50
Requires:       libgweather4
Requires:       libadwaita

%description
Ferah Shell is a GNOME Shell extension with a dock at its centre: a lightweight,
native-feeling dock in place of Dash to Dock or Dhruva, with Places, custom
launchers and window previews alongside a start menu, clipboard history, capture
tools, tray icons, a weather clock, calendar reminders and a file-operation
progress popover in the top bar.

This package installs the production build system-wide. It is an extension, not
an application: GNOME Shell loads it, so there is no desktop entry and no
launcher. Enable it from the Extensions application or with
`gnome-extensions enable ferah-shell@ferah.dev` after logging out and back in.

%prep
%autosetup -n %{name}-%{version}

%build
# Yarn 4 is vendored in the tree, and the project's own scripts shell out to
# `yarn`; invoke the release directly instead of inventing a shim, and run the
# same steps as scripts/build.sh with the dev-only bundles left out.
yarncc="node .yarn/releases/yarn-4.14.1.cjs"
$yarncc install --immutable
$yarncc clear
$yarncc build:css
$yarncc build:ts

cp metadata.json LICENSE CREDITS.md dist/
cp -r data/schemas data/icons data/media dist/
glib-compile-schemas dist/schemas/
scripts/i18n.sh compile

%install
ext=%{buildroot}%{extdir}
mkdir -p "$ext"
cp -a dist/. "$ext"/

# The development entry point and its DevTool bundle are a separate artifact
# (`just package development`) and must not ship in the system install.
rm -rf "$ext/dev" "$ext/extension.dev.js" "$ext/target"

# ExtensionBase.getSettings() loads the schema from the extension's own schemas/
# directory, so the system package compiles it in place instead of relying on the
# glib-2.0/schemas trigger.
glib-compile-schemas "$ext/schemas/"

%check
ext=%{buildroot}%{extdir}
test -f "$ext/metadata.json"
test -f "$ext/extension.js"
test -f "$ext/schemas/gschemas.compiled"
test ! -e "$ext/extension.dev.js"
grep -q '"uuid": "%{uuid}"' "$ext/metadata.json"
grep -q '"version-name": "%{version}"' "$ext/metadata.json"
gsettings --schemadir "$ext/schemas" list-keys org.gnome.shell.extensions.ferah-shell >/dev/null

# The unit suite is pure Node and covers the module catalog, schema keys and the
# Shell-free logic (including the temperature formatter).
yarncc="node .yarn/releases/yarn-4.14.1.cjs"
$yarncc test:unit

%files
%license LICENSE
%doc CHANGELOG.md CONTRIBUTING.md README.md
%{_datadir}/gnome-shell/extensions/%{uuid}/

%changelog
* Tue Dec 01 2026 corngoblin <corngoblin@users.noreply.github.com> - 52.16-1
- The panel temperature follows the unit selected in GNOME Weather: the
  'default' value of org.gnome.GWeather4 temperature-unit is passed through to
  libgweather instead of being turned into Celsius, so a non-metric locale sees
  the same degrees in the bar as in the Weather app.
- Reverts 52.15's weather-pill width floor, which changed the layout for a
  truncation theory that never reproduced; the reported symptom was the unit.

* Tue Dec 01 2026 corngoblin <corngoblin@users.noreply.github.com> - 52.15-1
- First RPM: the production extension installed system-wide under
  /usr/share/gnome-shell/extensions/ferah-shell@ferah.dev, with the GSettings
  schema compiled in place and the shipped translations built.
- Includes the 52.15 fix: the weather pill reports its natural width as its
  minimum, so a panel that runs short of space can no longer allocate a
  temperature reading a box narrower than its own digits.
