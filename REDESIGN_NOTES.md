# SolarEase frontend redesign

The frontend has been restyled around the supplied Solar Citizen screen recording while retaining SolarEase branding and existing Flask route destinations.

## Visual direction
- Deep charcoal / near-black surfaces, warm white typography and SolarEase orange accents.
- Compact responsive navigation with SolarEase links and a clear estimate action.
- Split editorial hero, rooftop solar imagery sampled from the supplied reference recording, numbered service cards, process strip, package cards, quick estimate panel and a dark footer.
- The reference rooftop image is stored locally at `app/static/img/solar-rooftop-reference.jpg`; no third-party image request is required for the hero.

## Application pages
- Customer portal uses one consistent sidebar/topbar/content shell and the same charcoal/orange identity.
- Customer survey, project, quotation, payment, installation and profile views inherit the shared customer shell.
- Staff/admin role dashboards use the same orange/charcoal palette while retaining their existing role navigation and data layouts.
- Login and registration screens, staff login, public information pages and standard dashboard pages were recolored to match.
- Landing navigation and footer links point to SolarEase Flask endpoints rather than the reference brand's links.

## Preserved
- Existing Flask route names, form actions, Jinja data bindings, package loops, customer workflows and dashboard structures.
- No backend route, database schema or authentication logic was intentionally changed.

## Verification
- Python compile check passed.
- All Jinja templates parse successfully.
- Inline JavaScript syntax checks passed.
- Main stylesheet brace checks passed.
- Full Flask/browser runtime testing was not possible in this environment because Flask dependencies are not installed here. Please run the app locally and test the live auth, dashboard, survey, quotation and payment flows.
