# Roadmap

## Kit

- Build for a newer MicroPython release, so your module can move to it by
  changing one tag.
- Build native modules for representation-C firmware. Generated import code
  already refuses firmware with a different object representation.
- Have an `armv7emsp` module refuse soft-float firmware without writing that
  check yourself, and load the file on both float ABIs under QEMU in CI.
- Use dotted provider names with `module_api.h`, keep exported tables read-only,
  and get clear import errors for missing dependencies or incompatible providers
  even with a locked heap or a shadowed `ImportError`.
