# Roadmap

## Kit

- Build for a newer MicroPython release, so your module can move to it by
  changing one tag.
- Have a native module refuse firmware with a different object representation,
  without writing that check yourself.
- Use dotted provider names with `module_api.h`, keep exported tables read-only,
  and get clear import errors for missing dependencies or incompatible providers
  even with a locked heap or a shadowed `ImportError`.
