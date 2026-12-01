Name:           nautilus-my-computer
Version:        0.13.4
Release:        1%{?dist}
Summary:        My Computer view for GNOME Files: drives, volumes and network mounts

License:        MIT
URL:            https://github.com/yannmasoch/nautilus-my-computer
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  gettext
BuildRequires:  make
BuildRequires:  python3
BuildRequires:  glib2

# nautilus-python owns the plugin directory the extension installs into.
Requires:       nautilus-python
# Neither of these is visible to the automatic dependency generator: the code
# imports Adw at module level and pycairo in widgets.py, and nautilus-python
# depends on neither. Without them the plugin dies on import inside Nautilus.
Requires:       libadwaita
Requires:       python3-cairo
# The package exists to extend Files; on a system without the application it
# would install silently and never load.
Requires:       nautilus
# Optional, both guarded in widgets.py: without the GnomeDesktop typelib the file
# previews fall back to the plain icon, and without GStreamer's pbutils the video
# Dimensions row is simply absent. A minimal install should not be forced to
# carry either, so they are Recommends rather than Requires.
Recommends:     gnome-desktop4
Recommends:     gstreamer1-plugins-base

%description
My Computer is a custom view for GNOME Files (Nautilus) that shows the machine's
drives, volumes and network mounts in one panel, grouped into System, Devices and
Drives, Removable Devices and Network Volumes, with usage bars, context menus,
live refresh and mount/unmount/eject actions.

It is a nautilus-python extension, not an application: there is no desktop entry
and nothing to launch. It appears as a sidebar entry in Files once
nautilus-python loads it, which happens the next time Nautilus starts.

%prep
%autosetup

%build
# make build py_compiles every module and compiles the .mo files; the project
# ships 22 translations and builds them with msgfmt.
make build

%install
%make_install
%find_lang %{name}

%check
# The installed tree must contain exactly what nautilus-python looks for.
ext=%{buildroot}%{_datadir}/nautilus-python/extensions
test -f "$ext/%{name}.py"
test -f "$ext/nautilus_my_computer/main.py"
test -f "$ext/nautilus_my_computer/icons/view-column-symbolic.svg"
test -f %{buildroot}%{_datadir}/glib-2.0/schemas/io.github.yannmasoch.nautilus-my-computer.gschema.xml
test "$(ls -d %{buildroot}%{_datadir}/locale/*/LC_MESSAGES/%{name}.mo | wc -l)" -ge 20
# --strict fails on unknown keys or types, which is what a schema typo looks like.
glib-compile-schemas --strict --dry-run %{buildroot}%{_datadir}/glib-2.0/schemas
# %%find_lang must have found the translations, not silently produced an empty list.
test -s %{name}.lang

%files -f %{name}.lang
%license LICENSE
%doc CHANGELOG.md CONTRIBUTING.md README.md
%{_datadir}/nautilus-python/extensions/%{name}.py
%{_datadir}/nautilus-python/extensions/nautilus_my_computer/
%{_datadir}/glib-2.0/schemas/io.github.yannmasoch.nautilus-my-computer.gschema.xml

%changelog
* Tue Dec 01 2026 corngoblin <corngoblin@users.noreply.github.com> - 0.13.4-1
- First RPM for Emporium, following upstream 0.13.4: the nautilus-python
  extension installed into nautilus-python's plugin directory with its 22
  translations compiled by %%find_lang, and the GSettings schema left to glib2's
  schema file trigger so no scriptlet is needed.
- libadwaita, python3-cairo and nautilus are explicit Requires because the
  automatic generator cannot see them (a typelib and a Python module), and the
  plugin fails on import without the first two.
- gnome-desktop4 and gstreamer1-plugins-base are Recommends, not Requires: the
  thumbnail factory and video dimensions probe are both guarded, so the extension
  works without them.
