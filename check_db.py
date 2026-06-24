import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from app import app, Page, Case
with app.app_context():
    print('=== Pages ===')
    for p in Page.query.all():
        print('  ID=%d title=%s is_homepage=%s' % (p.id, p.title, p.is_homepage))
    print('=== Cases ===')
    for c in Case.query.all():
        print('  ID=%d title=%s vendor=%s' % (c.id, c.title, c.vendor))
    print('Total: %d pages, %d cases' % (Page.query.count(), Case.query.count()))
