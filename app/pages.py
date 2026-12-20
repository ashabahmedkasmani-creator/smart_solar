"""Public marketing pages (solutions, monitoring, projects, locations, FAQ, legal).

Contact details and city copy live in this file so they can be edited in one place.
"""
from flask import abort, flash, redirect, render_template, request, url_for

# Replace these with the real company details before going live.
CONTACT = {
    'phone': '+92 300 123 4567',
    'phone_alt': '+92 51 987 6543',
    'whatsapp': '923001234567',
    'email': 'info@smartsolar.pk',
    'support_email': 'support@smartsolar.pk',
    'address': 'Blue Area, Islamabad, Pakistan',
    'hours': 'Monday to Saturday, 9am to 6pm',
}

CITIES = [
    {'slug': 'karachi', 'name': 'Karachi', 'disco': 'K-Electric',
     'summary': 'Strong sun most of the year, plus salt air and humidity near the coast.',
     'points': [
         'Coastal air is hard on metal, so we specify corrosion-resistant mounting and check fixings during service visits.',
         'Long, hot summers push air-conditioning load up, which is where solar saves the most.',
         'Net-metering applications go through K-Electric. We prepare and follow the paperwork for you.']},
    {'slug': 'lahore', 'name': 'Lahore', 'disco': 'LESCO',
     'summary': 'High summer demand and a dusty, smoggy winter that can pull output down.',
     'points': [
         'Smog and dust build up on panels, so we place them where cleaning is easy and suggest a cleaning routine.',
         'Many homes here have tight rooftops, so layout and shading checks matter during the survey.',
         'Net-metering applications go through LESCO.']},
    {'slug': 'islamabad', 'name': 'Islamabad', 'disco': 'IESCO',
     'summary': 'A milder climate, sloped roofs in some sectors and a real monsoon season.',
     'points': [
         'We check roof type and wind exposure before choosing a mounting structure.',
         'Cloudier spells in monsoon and winter are factored into how we size your system.',
         'Net-metering applications go through IESCO.']},
    {'slug': 'rawalpindi', 'name': 'Rawalpindi', 'disco': 'IESCO',
     'summary': 'Dense neighbourhoods, older wiring and frequent load-shedding in some areas.',
     'points': [
         'We inspect the existing electrical panel and earthing before we add anything to it.',
         'Hybrid systems with batteries are popular where outages are common.',
         'Net-metering applications go through IESCO.']},
    {'slug': 'faisalabad', 'name': 'Faisalabad', 'disco': 'FESCO',
     'summary': 'Industrial and commercial demand, with dust from surrounding farmland.',
     'points': [
         'Factories and workshops run heavy daytime loads, which suits grid-tied solar well.',
         'Dusty conditions mean regular panel cleaning is part of the maintenance plan.',
         'Net-metering applications go through FESCO.']},
    {'slug': 'multan', 'name': 'Multan', 'disco': 'MEPCO',
     'summary': 'Some of the strongest sunshine in the country, and very hot panels in summer.',
     'points': [
         'Panels lose a little efficiency when very hot, so we leave airflow under the array.',
         'High irradiance means systems here often pay back faster than in cloudier cities.',
         'Net-metering applications go through MEPCO.']},
    {'slug': 'peshawar', 'name': 'Peshawar', 'disco': 'PESCO',
     'summary': 'Hot summers, dust, and a mix of old city homes and newer housing schemes.',
     'points': [
         'Older rooftops get a structural check before panels go on.',
         'We size for summer cooling load and for winter heating where homes use electricity for it.',
         'Net-metering applications go through PESCO.']},
    {'slug': 'hyderabad', 'name': 'Hyderabad', 'disco': 'HESCO',
     'summary': 'Hot, dry and sunny for much of the year, with long outages in some areas.',
     'points': [
         'Hybrid and off-grid options are common where the grid is unreliable.',
         'Dust is the main upkeep issue, so we plan for easy access to the array.',
         'Net-metering applications go through HESCO.']},
]

FAQS = [
    ('How do I know what size system I need?',
     'It depends on your monthly electricity use, your roof space and whether you want battery backup. Start with the solar calculator for a rough size, then book a survey and our engineer will confirm it on site.'),
    ('What is the difference between on-grid, hybrid and off-grid?',
     'On-grid systems work with the grid and have no batteries. Hybrid systems have batteries and keep key appliances running during outages. Off-grid systems run on solar and batteries alone and suit places with no grid connection.'),
    ('Do you handle net-metering?',
     'Yes. We prepare and submit the application to your electricity distribution company and follow it up. Net-metering rules and rates change from time to time, so we confirm the current terms with you before you commit.'),
    ('How long does installation take?',
     'A typical home system is installed in a few days once equipment is on site. Net-metering approval is separate and depends on your distribution company.'),
    ('What warranties do I get?',
     'Panels, inverters and batteries carry the manufacturer warranties listed on your quotation. You can see them for each package, and your warranty details are stored in your customer dashboard.'),
    ('Can I track my system once it is installed?',
     'Yes. Monitoring shows what your system is producing and flags problems so they can be looked at early. See the monitoring page for details.'),
    ('What does the free survey include?',
     'An engineer visits, checks your roof, shading, electrical panel and usage, then gives you a recommended system and a written quotation.'),
    ('How do I pay?',
     'Payment is tied to the stages in your quotation. You can see what is due and pay from your customer dashboard.'),
]


def register_pages(app):
    @app.context_processor
    def inject_site():
        return {'SITE': CONTACT, 'CITIES': CITIES}

    @app.route('/solutions')
    def solutions():
        return render_template('landing_page/solutions.html')

    @app.route('/monitoring')
    def monitoring():
        return render_template('landing_page/monitoring.html')

    @app.route('/projects')
    def projects():
        return render_template('landing_page/projects.html')

    @app.route('/locations')
    def locations():
        return render_template('landing_page/locations.html')

    @app.route('/solar-installation/<slug>')
    def city_page(slug):
        city = next((c for c in CITIES if c['slug'] == slug), None)
        if not city:
            abort(404)
        return render_template('landing_page/city.html', city=city)

    @app.route('/faq')
    def faq():
        return render_template('landing_page/faq.html', faqs=FAQS)

    @app.route('/careers')
    def careers():
        return render_template('landing_page/careers.html')

    @app.route('/privacy-policy')
    def privacy():
        return render_template('landing_page/privacy.html')

    @app.route('/terms')
    def terms():
        return render_template('landing_page/terms.html')
