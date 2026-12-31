# SPDX-FileCopyrightText: 2026 Brad Barnett
#
# SPDX-License-Identifier: MIT
"""Plan, check and record the native module files a workflow builds.

`plan` reads a module's `package.json` and checks that its pins agree,
`header` checks a built `.mpy`, `manifest` records the release files and
their checksums, and `verify` checks a folder against that record.
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

# The architecture numbers in a native .mpy header.
ARCHS = ["", "x86", "x64", "armv6", "armv6m", "armv7m", "armv7em", "armv7emsp", "armv7emdp",
         "xtensa", "xtensawin", "rv32imc", "rv64imc"]
MANIFEST = "release-manifest.json"
PIN = re.compile(r"^[ \t]*NATMOD_KIT_REF[ \t]*\?=[ \t]*(\S+)", re.M)
USES = re.compile(r"micropython-natmod/\.github/workflows/natmod-\w+\.yml@([^\s\"']+)")


def read_package(path):
    """Return a module's version and its `native_release` entry."""
    package = json.loads(Path(path).read_text(encoding="utf-8"))
    release = package.get("native_release")
    if not package.get("version") or not release:
        raise ValueError("%s needs a version and a native_release entry" % path)
    missing = [key for key in ("micropython", "mpy", "archs", "asset", "module") if not release.get(key)]
    if missing:
        raise ValueError("%s: native_release has no %s" % (path, ", ".join(missing)))
    if "{arch}" not in release["asset"]:
        raise ValueError("%s: native_release.asset needs {arch}" % path)
    return package["version"], release


def check_pins(root, makefile, kit_ref):
    """Check the Makefile and the caller's workflows name the same kit tag."""
    pin = PIN.search(Path(makefile).read_text(encoding="utf-8"))
    if pin is None or pin[1] != kit_ref:
        found = pin[1] if pin else "nothing"
        raise ValueError("%s: NATMOD_KIT_REF is %s, but kit-ref is %s" % (makefile, found, kit_ref))
    for workflow in sorted(Path(root, ".github/workflows").glob("*.y*ml")):
        for ref in USES.findall(workflow.read_text(encoding="utf-8")):
            if ref != kit_ref:
                raise ValueError("%s uses the kit at %s, but kit-ref is %s" % (workflow, ref, kit_ref))


def plan(root, module_dir, makefile_dir, kit_ref, release_tag):
    """Return the outputs a build needs, as a dict of strings."""
    module = Path(root, module_dir)
    version, release = read_package(module / "package.json")
    if kit_ref:
        check_pins(root, module / makefile_dir / "Makefile", kit_ref)
    if release_tag and release_tag != "v" + version:
        raise ValueError("tag %s doesn't match package.json version %s" % (release_tag, version))
    return {
        "archs": json.dumps(release["archs"]),
        "micropython": release["micropython"],
        "module": release["module"],
        "name": Path(release["module"]).stem,
        "asset": release["asset"],
    }


def check_header(path, arch, package_json):
    """Check a built file's `.mpy` version and architecture."""
    _, release = read_package(package_json)
    header = Path(path).read_bytes()[:4]
    if len(header) < 4 or header[:1] != b"M":
        raise ValueError("%s isn't a .mpy file" % path)
    found = "%d.%d" % (header[1], header[2] & 3)
    number = (header[2] >> 2) & 0x2F
    name = ARCHS[number] if number < len(ARCHS) else str(number)
    if found != release["mpy"] or name != arch or arch not in release["archs"]:
        raise ValueError("%s: header says .mpy %s for %s; package.json says %s for %s"
                         % (path, found, name, release["mpy"], arch))
    return ".mpy %s for %s" % (found, arch)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def manifest(package_json, folder, repository, commit, kit_ref, release_tag):
    """Write `release-manifest.json` beside the built files."""
    version, release = read_package(package_json)
    assets = {}
    for arch in release["archs"]:
        name = release["asset"].format(arch=arch)
        path = Path(folder, name)
        evidence = json.loads(Path(folder, name + ".json").read_text(encoding="utf-8"))
        assets[name] = sha256(path)
        if evidence["sha256"] != assets[name]:
            raise ValueError("%s doesn't match its evidence file" % name)
    record = {
        "repository": repository,
        "commit": commit,
        "version": version,
        "tag": release_tag,
        "dry_run": not release_tag,
        "kit_ref": kit_ref,
        "micropython": release["micropython"],
        "mpy": release["mpy"],
        "assets": assets,
    }
    Path(folder, MANIFEST).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def verify(folder, commit):
    """Check that every file the manifest names is in `folder`, unchanged."""
    record = json.loads(Path(folder, MANIFEST).read_text(encoding="utf-8"))
    if record["commit"] != commit:
        raise ValueError("the files were built from %s, not %s" % (record["commit"], commit))
    if not record["assets"]:
        raise ValueError("the manifest names no files")
    for name, checksum in record["assets"].items():
        if sha256(Path(folder, name)) != checksum:
            raise ValueError("%s doesn't match the manifest" % name)
    return "%d files match the manifest" % len(record["assets"])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for command, names in (
        ("plan", ("root", "module_dir", "makefile_dir", "kit_ref", "release_tag")),
        ("header", ("path", "arch", "package_json")),
        ("manifest", ("package_json", "folder", "repository", "commit", "kit_ref", "release_tag")),
        ("verify", ("folder", "commit")),
    ):
        sub = commands.add_parser(command)
        for name in names:
            sub.add_argument(name)
    args = vars(parser.parse_args())
    function = {"plan": plan, "header": check_header, "manifest": manifest, "verify": verify}[args.pop("command")]
    try:
        result = function(**args)
    except (ValueError, OSError, KeyError) as error:
        sys.exit("natmod_release: %s" % error)
    if isinstance(result, dict):
        # One name=value line each, ready for $GITHUB_OUTPUT.
        print("\n".join("%s=%s" % item for item in result.items()))
    elif result:
        print(result)


if __name__ == "__main__":
    main()
