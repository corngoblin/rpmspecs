# nautilus-my-computer

A "My Computer" view for GNOME Files: drives, volumes and network mounts in one
panel, with usage bars, context menus and mount/unmount/eject actions.

- **Upstream:** <https://github.com/yannmasoch/nautilus-my-computer> (MIT)
- **Version:** 0.13.4 (tag `v0.13.4`, 2026-11-02)
- **COPR package:** `nautilus-my-computer` in `monkeygold/Emporium`, SCM from
  this repository, `subdirectory: packages/nautilus-my-computer/`

## What it installs

```
/usr/share/nautilus-python/extensions/nautilus-my-computer.py
/usr/share/nautilus-python/extensions/nautilus_my_computer/*.py, icons/*.svg
/usr/share/glib-2.0/schemas/io.github.yannmasoch.nautilus-my-computer.gschema.xml
/usr/share/locale/<lang>/LC_MESSAGES/nautilus-my-computer.mo   (22 locales)
/usr/share/doc/nautilus-my-computer/{README,CHANGELOG,CONTRIBUTING}.md
/usr/share/licenses/nautilus-my-computer/LICENSE
```

50 files, `noarch`. There is **no desktop entry and no binary**: it is a
nautilus-python plugin, so Files loads it the next time Nautilus starts and there
is nothing to launch.

## Deviations from the spec upstream ships in `packaging/copr/`

Upstream's own spec requires only `nautilus-python` and `libadwaita`, and that is
not enough — installing it on a clean system yields
`ValueError: Namespace Adw not available`, then `ModuleNotFoundError: No module
named 'cairo'` once Adw is added. The imports are at module level in `main.py`
and `widgets.py`, so the plugin dies inside Nautilus before it registers anything:

- `Requires: libadwaita` — the `Adw-1` typelib (not a soname, so the generator
  cannot see it).
- `Requires: python3-cairo` — `import cairo` in `widgets.py`; nothing in the
  nautilus-python chain pulls it in.
- `Requires: nautilus` — `nautilus-python` only requires `nautilus-extensions`
  (the library), so without this the package can land on a system with no Files
  and never load.

Verified after the change: on a clean Fedora 45 container the RPM alone pulls
`nautilus`, `nautilus-python`, `libadwaita`, `python3-cairo`, `gtk4` and
`graphene`, and the entry point imports successfully as `nobody`.

Guarded optional runtime stays in `Recommends`: `gnome-desktop4` (thumbnail
factory; falls back to the plain icon) and `gstreamer1-plugins-base` (video
Dimensions row; simply absent without it).

## Schema handling

The XML goes to `/usr/share/glib-2.0/schemas` and **nothing else is needed**:
`glib2` carries a `%transfiletriggerin`/`%transfiletriggerpostun` on that
directory, so the schema is compiled on install and on removal. There is no
scriptlet in the spec, and after `dnf remove` the schema is unregistered
(`gsettings list-schemas | grep -c nautilus-my-computer` → 0).

## %check

`make build` (py_compile + msgfmt) runs in `%build`; `%check` then asserts the
installed tree has the entry point, `nautilus_my_computer/main.py`, the symbolic
icon, the schema and at least 20 `.mo` files, that a non-empty `%{name}.lang` was
produced, and that the schema passes `glib-compile-schemas --strict --dry-run`.

## Testing note

The Fedora **container image** sets `tsflags=nodocs` and
`%_install_langs en_US`, which silently skips `%doc` and every non-`en_US`
translation. A lifecycle test inside one must clear both (edit `/etc/dnf/dnf.conf`,
write `%_install_langs all` to `/etc/rpm/macros.langs`) or it will report
"translations: 0" against a perfectly good package.
