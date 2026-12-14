# repanier-demo-panel

A **reference extension** for [Repanier](https://github.com/pcolmant/repanier):
it injects a visible panel into two core screens (the dashboard and the
"Report / lists" screen) and owns one small database table, to demonstrate
every rule of the extension contract described in
`docs/EXTENSIONS.md` of the core.

## What it demonstrates

- the `AppConfig` contract: `repanier_ready()`, and the
  `repanier_panels` dict of UI slots;
- a **callable panel** that reads its own model and renders a template;
- an extension-owned table with its **own migration chain** (one chain,
  shared by every instance - unlike the per-site migrations of the core);
- a **foreign key pointing core-ward only** (`"repanier.Customer"` by
  string reference) with the migration dependency anchored on
  `("repanier", "__latest__")`, robust against the per-site migration
  chains of the core;
- per-site **activation from the `.ini`**: the extension runs on the
  instances that activate it, and only those.

## Install

```bash
pip install git+https://github.com/pcolmant/repanier-demo-panel.git@v1.0.0
```

(or `pip install -e /path/to/repanier-demo-panel` for local development)

## Activate on an instance

In the `.ini` of the site, section `[DJANGO_SETTINGS]`:

```ini
DJANGO_SETTINGS_INSTALLED_EXTENSIONS=demo_panel.apps.DemoPanelConfig
```

(several extensions are separated by commas). Then restart the instance and
run `manage.py migrate demo_panel` once - its table lands in the same
database as the core, prefixed with the app label.

Deactivate by emptying the key: the tables and data stay, the extension can
be reactivated at any time.

## The panel

A green card appears at the end of the dashboard and of the
"Report / lists" screen. It counts the rows of its own table - proof that
the whole chain works: registry discovery, migration, model, callable panel,
template.

## License

This package is released under the MIT license (see `LICENSE`).
The [Repanier](https://github.com/pcolmant/repanier) core remains subject to
its own license.
