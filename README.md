# repanier-demo-panel

A **reference extension** for [Repanier](https://github.com/pcolmant/repanier):
it contributes a visible card to two core screens (the dashboard and the
"Report / lists" screen) and owns one small database table, to demonstrate
every rule of the extension contract described in
`docs/EXTENSIONS.md` of the core.

## What it demonstrates

- the `AppConfig` contract: `repanier_ready()`, and the `repanier_cards`
  tuple of contributed cards;
- the **closed card taxonomy** of the core: each `Card` declares a
  `screen` (`dashboard` / `reports`), a business `category` among the seven
  official ones (`alerts`, `catalog`, `preparation`, `finance`,
  `analysis`, `members`, `group`) and a `kind` (`feature` full width /
  `memo` compact — `memo` only on the `reports` screen). A card declares
  **no placement**: the core owns it;
- a **callable card renderer** that reads its own model and renders a
  template;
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
pip install git+https://github.com/pcolmant/repanier-demo-panel.git@v1.0.2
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

## The cards

Six memo cards appear, framed by the core exactly like its own cards (on the dashboard: cards with the same colored line):
- **demo-note-count** in the **Group dynamics** category of the dashboard (`screen="dashboard"`, `category="group"`) - counts the rows of the extension's own table;
- **demo-last-note** in the **Group members** category of the dashboard (`category="members"`) - shows the most recent row;
- **demo-last-note-group** in the **Group dynamics** category too (`category="group"`) - displayed side by side with the count card in the same grid;
- **demo-note-count-reports** in the **Analysis & audit** section of the "Report / lists" screen (`screen="reports"`, `category="analysis"`);
- **demo-last-note-reports** in the **Catalog & offer** section of the "Report / lists" screen (`category="catalog"`) - shows the most recent row;
- **demo-last-note-analysis** in the **Analysis & audit** section too (`category="analysis"`) - side by side with the reports count card.

That is the proof that the whole chain works: registry discovery, migration, model, card renderers, templates.

## License

This package is released under the MIT license (see `LICENSE`).
The [Repanier](https://github.com/pcolmant/repanier) core remains subject to
its own license.
