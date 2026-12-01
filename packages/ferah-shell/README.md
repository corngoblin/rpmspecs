# ferah-shell

GNOME Shell extension — the dock, top-bar widgets and preferences window.

- **Upstream:** <https://github.com/corngoblin/ferah-shell> (private)
- **Version:** 52.15
- **Licence:** GPL-3.0-only
- **COPR package:** `ferah-shell` in `monkeygold/Emporium`, built from an
  uploaded SRPM

## What it installs

The production build of the extension, system-wide:

```
/usr/share/gnome-shell/extensions/ferah-shell@ferah.dev/
    metadata.json, extension.js, moduleCatalog.js, registry.js, prefs.js
    core/ dock/ panel/ desktop/ preferences/ privacy/ theme/ capture/
    clipboard/ patches/ shared/ device/
    schemas/org.gnome.shell.extensions.ferah-shell.gschema.xml
    schemas/gschemas.compiled
    icons/  media/  locale/<lang>/LC_MESSAGES/ferah-shell@ferah.dev.mo
    stylesheet.css, stylesheet-light.css, stylesheet-dark.css
/usr/share/doc/ferah-shell/   README, CHANGELOG, CONTRIBUTING
/usr/share/licenses/ferah-shell/LICENSE
```

There is **no desktop entry and no binary**: it is an extension, not an
application. GNOME Shell loads it from its extension directory, and the
preferences window is opened by the Extensions application or
`gnome-extensions prefs ferah-shell@ferah.dev`.

The GSettings schema is compiled **inside the extension directory** rather than
dropped into `/usr/share/glib-2.0/schemas`. `ExtensionBase.getSettings()` looks
for a `schemas/` subdirectory beside `metadata.json` and loads it as its own
schema source, so a system install works exactly like a user install and needs
no schema-trigger scriptlets.

## Why an uploaded SRPM instead of SCM

`corngoblin/ferah-shell` is private, so COPR cannot clone it and an SCM package
would never resolve a source. The SRPM carries the tarball, which is cut from the
release tag:

```bash
cd ~/Projects/ferah-shell
git archive --prefix=ferah-shell-52.15/ v52.15 -o ~/rpmbuild-fs/ferah-shell-52.15.tar.gz
```

`Source0: %{name}-%{version}.tar.gz` is deliberate and commented in the spec. When
the repository opens, switch to
`%{url}/archive/v%{version}/%{name}-%{version}.tar.gz` and wire the package as
SCM with `subdirectory: packages/ferah-shell/` — nothing else changes.

## Building

```bash
# from this repo, in a clean container (needs the tarball in ~/rpmbuild-fs)
podman run --rm -v ~/rpmbuild-fs:/work:z registry.fedoraproject.org/fedora:45 \
  bash -c 'dnf -y install rpm-build rpmdevtools dnf-plugins-core &&
           dnf -y builddep /work/SPECS/ferah-shell.spec &&
           rpmbuild -ba --define "_topdir /work" /work/SPECS/ferah-shell.spec'

# publish
copr-cli build monkeygold/Emporium ~/rpmbuild-fs/f45/SRPMS/ferah-shell-52.15-1.fc45.src.rpm
```

## Deviations from the upstream build script

`scripts/build.sh` runs `yarn build` and expects `yarn` on `PATH`. The spec calls
the repo's **vendored** Yarn 4 release (`.yarn/releases/yarn-4.14.1.cjs`) for the
same steps, which avoids shipping a shim or depending on Fedora's Yarn 1.

The development entry point (`extension.dev.js`) and its DevTool bundle (`dev/`)
are a separate artifact (`just package development`) and are removed after the
copy, so the system install is the same set of files as the production ZIP.

`%check` compiles nothing but verifies a lot: `metadata.json` uuid and
`version-name`, that `extension.js` and `schemas/gschemas.compiled` exist, that
`extension.dev.js` does not, that `gsettings --schemadir` lists the schema keys,
and then runs the project's 332 unit tests. `just` is a `BuildRequires` because
`tests/unit/project/documentation.test.ts` parses the justfile.
