---
name: campus-events-ui
description: Design or review Campus Events Django templates, responsive event discovery, registration feedback, and organizer or admin workflows in this repository.
---

# Campus Events UI

Start with the affected route in events/views.py and its template. Match the shared navigation in templates/base.html and reuse tokens and layout classes from events/static/site.css. Use Persian copy, RTL layout, logical spacing and isolated usernames. Keep UTC explicit and preserve machine-readable input values.

- Use the campus panorama for discovery and category artwork for event cards. Keep decorative SVGs out of the accessibility tree. Pair each illustration with its text category. Provide a fallback when a category is added.
- Keep search and categories usable together through GET parameters. Make clearing filters and recovering from zero results obvious. Keep dates, location and availability visible before opening a card.
- Preserve the distinction between joining a queue and confirming a place. Show queue position, closed registration and cancelled events explicitly. Use server state from events/services.py. Preserve ownership checks, POST and CSRF on mutations.
- After login return the visitor to the selected event. Keep organizer actions separate from student actions. Label user management controls with the account being changed.
- Review long titles, field errors, empty lists and keyboard navigation. At phone widths use a single reading column, visible focus, wrapping controls and touch targets around 44px. Respect reduced motion.
- For visual review use local demo data. Report which pages, roles and widths were actually checked. A changed interface may require updating the walkthrough in README.md.
