# Campus Events: agent instructions

For interface work, read [.agents/skills/campus-events-ui/SKILL.md](.agents/skills/campus-events-ui/SKILL.md).

## Architecture
Pattern: Django MVT with an explicit service layer.

- `events/models.py`: persistence, constraints and role representation.
- `events/services.py`: R1–R7, authorization and atomic mutations. Lock the Event row before reading or changing registrations or capacity.
- `events/views.py`: HTTP, forms, rendering and redirects; mutations must call services.
- `events/forms.py`: input validation; templates render only.
- Read queries may live in views. Writes to events and registrations must go through services. Admins can edit existing events and covers. Keep participant lists, survey responses and cancellation restricted to the owning organizer.
- Keep each user in exactly one role. Enforce access on the server.

## Quality
- Add automated tests for each business rule and permission boundary, including concurrent registrations.
- Run `python manage.py test` and check migrations before changes are delivered.
- Use Django conventions, explicit field lists, small functions and committed migrations. Never commit secrets or local databases.
