# Obsidian Integration Notes

Some presentation features are intentionally better suited for the future Obsidian interface than for the CLI.

The long-term UI plan includes both a standalone Linux/Windows client and an Obsidian plugin. The plugin should provide the native vault experience, while the standalone client can provide a larger workbench and open files in Obsidian when useful.

## Source Display

The CLI should show clean source references:

```text
[^chunk_001] notes/agent.md#chunk_001
```

The structured API should return the same sources as machine-readable objects so that Obsidian or a general agent can render them differently.

For UI rendering, call the JSON API with `render_mode: "obsidian"` so the response includes `rendered.answer_markdown`, footnotes, and source cards.

The Obsidian integration can later render these as clickable links:

```text
[[agent#AI Agent]]
```

or as `obsidian://open` links when needed.

## Metadata Display

Fields such as `created`, `updated`, `last_reviewed`, `familiarity`, `difficulty`, `importance`, `review_count`, and `next_review` should not dominate normal answers.

In Obsidian, these fields can be shown as:

- YAML frontmatter in the note.
- A collapsible metadata block.
- A footnote or callout near the title.
- A hover preview in a plugin or rendered view.

## Hover Footnotes

Hover previews and click-to-open source pages require an interface layer.

The CLI can only show text references. Obsidian or a web UI can provide:

- Hover cards for source metadata.
- Clickable source links.
- Separate source detail panes.
- Footnote-style citations attached to answer sentences.

See `docs/ui_design_plan.md` for the initial UI plan.
