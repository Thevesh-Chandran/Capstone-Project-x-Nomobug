from pathlib import Path
from scripts.release_business_analytics import appointment_address_fingerprint, business_output_version

ROOT=Path(__file__).resolve().parents[1]

def test_district_change_creates_new_immutable_sidecar_version():
    before={'sales':[{'district':'Unassigned','sales_rm':100}],'services':[]}
    after={'sales':[{'district':'Petaling','sales_rm':100}],'services':[]}
    assert business_output_version(ROOT,before,[])!=business_output_version(ROOT,after,[])

def test_warehouse_row_order_does_not_change_version():
    a={'sales':[{'district':'A'},{'district':'B'}],'services':[]}
    b={'sales':list(reversed(a['sales'])),'services':[]}
    assert business_output_version(ROOT,a,[])==business_output_version(ROOT,b,[])


def test_reviewed_appointment_fingerprint_tracks_address_and_fallback_notes():
    event = {'location': 'Kuala Lumpur', 'description': 'First visit'}
    address = 'Jalan One'
    original = appointment_address_fingerprint(event, address)
    assert appointment_address_fingerprint({**event, 'description': 'Second visit'}, address) == original
    assert appointment_address_fingerprint({**event, 'location': 'Petaling'}, address) != original
    assert appointment_address_fingerprint(event, 'Jalan Two') != original
    assert appointment_address_fingerprint(event, None) != appointment_address_fingerprint(
        {**event, 'description': 'Meet the client in Petaling'}, None)
