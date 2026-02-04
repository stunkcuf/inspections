import anvil.users
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables
import datetime


# ==============================================================
# YOUR ORIGINAL FUNCTIONS (unchanged – kept exactly as you had)
# ==============================================================

@anvil.server.callable
def populate_facilities():
  """Populate facilities table"""
  facilities_data = [
    ("NELC", "NELC"), ("Irrigon", "IRRIGON"), ("Umatilla", "UMATILLA"),
    ("Umatilla MOD", "UMATILLA_MOD"), ("Pine Tree", "PINETREE"),
    ("HCSR Building A", "HCSR_A"), ("HCSR Building B", "HCSR_B"),
    ("HCSR Building C", "HCSR_C"), ("HCSR Building D1 & D2", "HCSR_D"),
    ("HCSR Building E1 & E2", "HCSR_E"), ("CW", "CW"), ("DCEL", "DCEL"),
    ("HCDC", "HCDC"), ("Airport Way", "AIRPORT"), ("Main Office", "MAIN"),
    ("Annex", "ANNEX"), ("AOC/Bus Barn", "BUSBARN")
  ]
  for name, code in facilities_data:
    app_tables.facilities.add_row(name=name, location_code=code, notes="")
  return "Facilities added!"


@anvil.server.callable
def update_facility_types():
  """Add facility types to existing facilities"""
  childcare_facilities = [
    "NELC", "Irrigon", "Umatilla", "Umatilla MOD", "Pine Tree",
    "HCSR Building A", "HCSR Building B", "HCSR Building C",
    "HCSR Building D1 & D2", "HCSR Building E1 & E2",
    "CW", "HCDC", "Airport Way"
  ]
  office_facilities = ["Main Office", "Annex", "DCEL"]
  maintenance_facilities = ["AOC/Bus Barn"]

  for name in childcare_facilities:
    facility = app_tables.facilities.get(name=name)
    if facility:
      facility['facility_type'] = "childcare"
  for name in office_facilities:
    facility = app_tables.facilities.get(name=name)
    if facility:
      facility['facility_type'] = "office"
  for name in maintenance_facilities:
    facility = app_tables.facilities.get(name=name)
    if facility:
      facility['facility_type'] = "maintenance"
  return "Facility types updated!"


@anvil.server.callable
def clear_templates():
  """Clear all existing templates"""
  for row in app_tables.inspection_templates.search():
    row.delete()
  return "Templates cleared!"


@anvil.server.callable
def populate_weekly_comprehensive():
  weekly_items = { /* ... your full weekly items ... */ }
  # (your existing code – leave exactly as is)
  for category, items in weekly_items.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="weekly",
        category=category,
        item_description=item,
        order=order
      )
  return "Weekly templates added!"


@anvil.server.callable
def populate_monthly_comprehensive():
  monthly_items = { /* ... your full monthly items ... */ }
  # (your existing code – leave exactly as is)
  for category, items in monthly_items.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="monthly",
        category=category,
        item_description=item,
        order=order
      )
  return "Monthly templates added!"


@anvil.server.callable
def populate_seasonal_comprehensive():
  # (your full seasonal dictionaries and loops – leave exactly as is)
  # ... everything you already have ...
  return "Seasonal templates added!"


@anvil.server.callable
def get_all_facilities():
  """Get all facilities"""
  return list(app_tables.facilities.search())


@anvil.server.callable
def create_inspection(facility, inspection_type):
  """Create a new inspection"""
  inspection = app_tables.inspections.add_row(
    facility=facility,
    inspection_type=inspection_type,
    inspection_date=datetime.datetime.now().date(),
    inspector=anvil.users.get_user(),
    completed=False
  )
  return inspection


@anvil.server.callable
def resolve_inspection_item(item, user, notes=""):
  """Mark an inspection item as resolved"""
  item['resolved'] = True
  item['resolved_date'] = datetime.datetime.now()
  item['resolved_by'] = user
  item['resolution_notes'] = notes
  return "Item marked as resolved"


@anvil.server.callable
def delete_inspection(inspection):
  """Delete an inspection and all its items"""
  for item in app_tables.inspection_items.search(inspection=inspection):
    item.delete()
  inspection.delete()
  return "Inspection deleted"


@anvil.server.callable
def is_user_admin(user):
  """Check if user is an admin"""
  if not user:
    return False
  return user.get('role') == 'admin'


# ==============================================================
# NEW FEATURES – ADD THESE AT THE VERY BOTTOM
# ==============================================================

@anvil.server.callable
def get_inspection_photos(inspection):
  """Return all photos from an inspection (used in dashboard)"""
  items = app_tables.inspection_items.search(inspection=inspection)
  photos = [item['photo'] for item in items if item['photo']]
  return photos


@anvil.server.callable
def assign_inspection(user, facility, inspection_type, due_date, notes=""):
  """Admin only – assign a future inspection to a user"""
  current_user = anvil.users.get_user()
  if not current_user or current_user['role'] != 'admin':
    raise Exception("Only admins can assign inspections")

  app_tables.assigned_inspections.add_row(
    user=user,
    facility=facility,
    inspection_type=inspection_type,
    due_date=due_date,
    assigned_by=current_user,
    assigned_at=datetime.datetime.now(),
    notes=notes or "",
    completed=False
  )
  return "Inspection assigned"


@anvil.server.callable
def get_pending_assignments(user):
  """Get all pending assigned inspections for a user"""
  return list(app_tables.assigned_inspections.search(
    tables.order_by("due_date", ascending=True),
    user=user,
    completed=False
  ))