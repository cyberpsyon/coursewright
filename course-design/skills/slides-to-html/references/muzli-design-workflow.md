# Muzli Design Workflow

The design system is fixed (`visual-design-system.md`). Muzli keeps it current and fills gaps: it is consulted **per build only for patterns the system doesn't already cover**, plus a palette check whenever colors change. Muzli tools are deferred: load them with ToolSearch (`select:mcp__Muzli__get_references,mcp__Muzli__search_designs,mcp__Muzli__get_collection,mcp__Muzli__get_design,mcp__Muzli__check_palette`). If the connector isn't available, build from the system and note "Muzli refresh skipped (connector unavailable)" in the conversion report.

## When to call Muzli

| Situation | Call | Then |
|---|---|---|
| Every build | none, unless colors changed | Use the chosen direction as is |
| New brand or token change | `check_palette` with each color's role, `brand` set to colors read from the brand's live site or logo | Fix every flagged contrast issue; for an "AI look" flag, either name the reference that leads there or change the palette |
| A scene needs a pattern the system lacks (e.g., a timeline, a map, a comparison matrix, a new kind of simulation) | `get_references` (kind + sections), or `get_collection` for one UI pattern, or `search_designs` with `related` words | Open the strongest two or three images; pick the closest by kind, then audience or mood |
| User asks for a fresh look or a new direction | `get_references` for "interactive lesson page" with the scenes as sections, plus `search_designs` for the subject with synonyms | Propose options (each from different references) before building; add the chosen one as a new `assets/directions/<name>/` only if the user wants it kept |
| Checking current taste (optional) | `get_trending` | Context only; never chase a trend that hurts legibility |

## Rules (from Muzli's own guidance, applied to lessons)

1. **Build from references, not around them.** Name the two or three references used for any new pattern, and say what you take from each.
2. **Take the signature, not incidental details.** The signature is the thing people remember the reference for: often how it moves, or one bold idea. Don't copy its font or layout.
3. **The motif must mean something for the lesson.** A borrowed idea needs an instructional job (X-ray = inspect; shelf = actions; pinned stage = follow the flow). If it's decoration, drop it.
4. **Take the motion too.** Memorable sites move. Adapt the reference's motion within the motion system (purposeful, reduced-motion-safe).
5. **Watch for defaults.** AI tools keep landing on a few looks:
   - warm off-white with a serif headline and terracotta;
   - purple gradient on white;
   - dark page with one neon accent.

   If a design lands there, a reference must have led there; say which. The same goes for the first picture a topic's name suggests (a lock, a shield, a hooded hacker): keep it to a detail, if anything.
6. **Brand colors come from the brand.** Read them from the live site or logo, or ask the user. Never pick them.
7. **Look, don't copy.** No reproduced layouts. No Muzli images in the build. Keep source links when mentioning a reference, and credit designers by name when Muzli gives one (footer credits plus the conversion report).
8. **Different options start from different references.** When offering alternatives, don't reskin one reference three ways.
9. **Never publish through Muzli** (`publish_page`, `start_publish`) without the user's explicit request; it puts work online at muzli.space.

## Recording references

In the conversion report:

```markdown
## Design references (Muzli)
| Pattern | Reference | Designer | Link | Signature taken | Instructional meaning |
|---|---|---|---|---|---|
| Pinned story diagram | SYBIOSME — Halftone & 3D Scrollytelling | SYBIOSME (me.muz.li/sybiosme) | https://www.sybiosme.com/en | Scene transforms as you scroll | Follow the message through each check |
```

In the page: the footer `.credits` block lists each reference with its link, designer, and the idea taken.

## Adding a pattern to the system

When a refreshed pattern proves useful across decks, promote it:
1. Put the styles in the direction's `direction.css`, or in `core.css` if they are direction-neutral.
2. Register the behavior with `Lesson.register` in `core.js`, or in the direction's JS.
3. Add a markup example to `instructional-interactions.md`.
4. Add a QA step to `check_presentation.py` if it is a built-in component.
5. Record the references in `visual-design-system.md`.
