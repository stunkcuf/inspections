import anvil.users
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables
import datetime

# ════════════════════════════════════════════════════════════════════════
# DATA POPULATION FUNCTIONS
# These functions seed the database with facilities and inspection templates
# ════════════════════════════════════════════════════════════════════════

@anvil.server.callable
def populate_facilities_corrected():
  """Populate facilities table with correct list - safe from duplicates"""
  facilities_data = [
    ("Main Office", "MAIN", "office"),
    ("CCR&R", "CCRR", "office"),
    ("PEHS", "PEHS", "office"),
    ("PELC", "PELC", "childcare"),
    ("Annex", "ANNEX", "office"),
    ("LaGrande", "LAGRANDE", "childcare"),
    ("NELC", "NELC", "childcare"),
    ("Umatilla", "UMATILLA", "childcare"),
    ("Pine Tree", "PINETREE", "childcare"),
    ("CWELC", "CW", "childcare"),
    ("Victory Square", "VS", "childcare"),
    ("HCDC", "HCDC", "childcare"),
    ("HCSR Lil Pups", "HCSR", "childcare"),
    ("FACE", "FACE", "childcare"),
    ("Milton-Freewater", "MILTONFREE", "childcare"),
    ("Irrigon", "IRRIGON", "childcare"),
    ("Airport Way", "AIRPORT", "childcare"),
    ("Enterprise", "ENTERPRISE", "childcare"),
    ("Bus Barn", "BUSBARN", "maintenance"),
    ("Patriot Heights", "PATRIOT", "childcare")
  ]

  added_count = 0
  updated_count = 0

  for name, code, facility_type in facilities_data:
    # Check if facility already exists by name OR code
    existing = app_tables.facilities.get(name=name)
    if not existing:
      existing = app_tables.facilities.get(location_code=code)

    if existing:
      # Update existing facility instead of creating duplicate
      existing['name'] = name  # Update name in case it changed
      existing['location_code'] = code
      existing['facility_type'] = facility_type
      updated_count += 1
    else:
      # Create new facility
      app_tables.facilities.add_row(
        name=name,
        location_code=code,
        facility_type=facility_type,
        notes=""
      )
      added_count += 1

  return f"✅ {added_count} new facilities added, {updated_count} existing facilities updated!"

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

  updated_count = 0

  for name in childcare_facilities:
    facility = app_tables.facilities.get(name=name)
    if facility:
      facility['facility_type'] = "childcare"
      updated_count += 1

  for name in office_facilities:
    facility = app_tables.facilities.get(name=name)
    if facility:
      facility['facility_type'] = "office"
      updated_count += 1

  for name in maintenance_facilities:
    facility = app_tables.facilities.get(name=name)
    if facility:
      facility['facility_type'] = "maintenance"
      updated_count += 1

  return f"✅ {updated_count} facility types updated!"

@anvil.server.callable
def clear_templates():
  """Clear all existing templates"""
  count = 0
  for row in app_tables.inspection_templates.search():
    row.delete()
    count += 1
  return f"✅ {count} templates cleared!"

@anvil.server.callable
def populate_weekly_comprehensive():
  """Populate comprehensive weekly templates"""
  weekly_items = {
    'building_systems': [
      "Check HVAC units for unusual noises or temperature issues",
      "Inspect electrical panels for tripped breakers",
      "Check for water leaks in restrooms, kitchens, and common areas",
      "Test thermostats for proper operation",
      "Verify emergency lighting is functional",
      "Check boilers for proper pressure and ignition",
      "Inspect water heaters for correct temperature settings",
      "Test occupancy sensors and automated lighting controls"
    ],
    'common_areas': [
      "Inspect hallways for scuffed floors or lighting failures",
      "Check restrooms for leaks, clogs, or broken fixtures",
      "Test cafeteria equipment for safe operation (warmers, refrigerators, dishwashers)",
      "Inspect drinking fountains for water quality and pressure",
      "Check entryways for slipping hazards during wet weather"
    ],
    'outdoor_areas': [
      "Check playground structures for visible damage or loose fasteners",
      "Inspect parking lot for hazards and trip risks",
      "Check exterior lighting functionality (walkways, parking lots)",
      "Inspect outdoor stairwells for secure handrails",
      "Review fencing and gate integrity around playgrounds"
    ],
    'emergency_systems': [
      "Test fire alarms and smoke detectors",
      "Verify emergency exits are well-lit and unobstructed",
      "Check exit signage for functionality and visibility",
      "Confirm all doors lock and latch properly",
      "Test security cameras and access control panels"
    ]
  }

  count = 0
  for category, items in weekly_items.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="weekly",
        category=category,
        item_description=item,
        order=order
      )
      count += 1

  return f"✅ {count} weekly templates added!"

@anvil.server.callable
def populate_monthly_comprehensive():
  """Populate comprehensive monthly templates"""
  monthly_items = {
    'building_systems': [
      "Inspect HVAC units - check temperature regulation and unusual noises",
      "Replace or clean HVAC air filters according to manufacturer guidelines",
      "Check boiler pressure levels and proper ignition",
      "Test electrical panels for tripped breakers, overheating, or loose wiring",
      "Inspect all lighting fixtures and replace burnt-out bulbs or damaged ballasts",
      "Test occupancy sensors and automated lighting controls",
      "Flush water systems to prevent sediment buildup",
      "Verify water heaters operating at correct temperature settings",
      "Inspect insulation around pipes and mechanical equipment",
      "Confirm thermostats and control systems are calibrated correctly",
      "Check for pollutants, hazards and toxins accessible to children",
      "Inspect ventilation systems for proper airflow"
    ],
    'classrooms': [
      "Inspect flooring for loose tiles, damaged carpet, and tripping hazards",
      "Check windows for proper opening/closing and safety latches",
      "Verify classroom lighting levels and replace flickering or failed fixtures",
      "Inspect desks, chairs, and tables for stability and damage",
      "Test whiteboards and projectors for proper calibration",
      "Check all electrical outlets and power strips for safe operation",
      "Inspect HVAC vents for blockages caused by furniture or materials",
      "Ensure storage cabinets and shelving are secure and anchored",
      "Test classroom AV systems, speakers, and cables for clarity",
      "Inspect for any choking, strangulation, electrical, or drowning hazards",
      "Check that cribs, cots, feeding chairs meet CPSC/ASTM standards",
      "Verify play equipment is accessible only to age-appropriate children"
    ],
    'common_areas': [
      "Inspect hallways for floor damage or lighting failures",
      "Check cafeteria equipment (warmers, refrigerators, dishwashers) for safe operation",
      "Inspect restrooms for leaks, clogged drains, loose fixtures, broken hand dryers",
      "Test drinking fountains for water quality and pressure",
      "Inspect stairwells for secure handrails and non-slip treads",
      "Check entryways for slipping hazards",
      "Inspect cafeteria food preparation areas for cleanliness",
      "Check that toileting/diapering areas are separated from food prep areas",
      "Verify areas are clean and free from pests"
    ],
    'outdoor_areas': [
      "Check playground structures for loose fasteners or damaged surfaces",
      "Inspect playground surfacing for proper depth and evenness",
      "Verify playground equipment meets CPSC/ASTM standards",
      "Inspect sports fields for uneven ground, drainage issues, damaged turf",
      "Inspect outdoor lighting including walkway and parking lot fixtures",
      "Review fencing and gate integrity around playgrounds and athletic areas",
      "Check for hazards posed by bodies of water or vehicular traffic proximity",
      "Inspect outdoor play equipment for age-appropriate separation (infants/toddlers from preschoolers)"
    ],
    'emergency_systems': [
      "Test fire alarms, smoke detectors, and pull stations",
      "Inspect fire extinguishers for correct pressure and expiration dates",
      "Verify emergency exits are well-lit and unobstructed",
      "Inspect exit signage for functionality and visibility",
      "Check gym equipment (hoops, bleachers, mats) for wear and mechanical issues",
      "Test security cameras and access control panels",
      "Confirm all exterior and interior doors lock and latch properly",
      "Test emergency lighting and backup power systems",
      "Inspect PA systems for clarity and campus-wide coverage",
      "Verify alarm panels communicate properly with monitoring providers",
      "Check fire doors for automatic closing and proper latch function",
      "Verify fully-equipped and up-to-date first aid kits are accessible",
      "Check appropriate fire safety supplies are available"
    ],
    'safety_documentation': [
      "Log all inspections in digital system with date/time stamps",
      "Review emergency evacuation maps for accuracy and posting",
      "Verify child-specific health care and food allergy action plans are accessible",
      "Confirm food allergies are posted prominently where food is served",
      "Review incident reports and identify recurring safety issues"
    ]
  }

  count = 0
  for category, items in monthly_items.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="monthly",
        category=category,
        item_description=item,
        order=order
      )
      count += 1

  return f"✅ {count} monthly templates added!"

@anvil.server.callable
def populate_seasonal_comprehensive():
  """Populate comprehensive seasonal templates"""
  seasonal_summer = {
    'building_systems': [
      "Deep clean all classrooms, hallways, restrooms, and cafeterias",
      "Strip and refinish floors and perform full carpet extraction",
      "Disinfect all high-touch surfaces campus-wide",
      "Conduct full HVAC servicing (coils, filters, refrigerant, thermostats)",
      "Inspect and repair roof membranes, flashing, and drainage",
      "Inspect insulation, caulking, and thermal seals",
      "Service all mechanical equipment and perform preventive maintenance",
      "Repaint interior walls, doors, and high-traffic areas"
    ],
    'outdoor_areas': [
      "Service playground equipment and resurface where needed",
      "Reseal parking lots and repaint exterior lines",
      "Repair cracked sidewalks and exterior handrails",
      "Inspect and repair sports field irrigation systems",
      "Aerate and overseed sports fields as needed",
      "Trim trees and remove dead branches",
      "Inspect exterior walls and foundations for cracks",
      "Power wash exterior surfaces and entryways"
    ],
    'safety_systems': [
      "Complete annual fire safety inspection and certification",
      "Test all emergency lighting and backup generators",
      "Inspect and service fire extinguishers",
      "Update emergency contact lists and evacuation procedures",
      "Conduct comprehensive safety audit of all facilities"
    ]
  }

  seasonal_fall = {
    'building_systems': [
      "Test and tune heating systems (boilers, furnaces, radiators)",
      "Check for carbon monoxide leaks and inspect flues",
      "Replace HVAC filters before heating season",
      "Inspect insulation, caulking, and thermal seals",
      "Replace worn weather stripping on doors and windows",
      "Test thermostats and heating controls for proper operation",
      "Inspect pipes for proper insulation to prevent freezing",
      "Verify emergency generators and backup power systems operational"
    ],
    'outdoor_areas': [
      "Clean gutters and downspouts to prevent blockages and ice dams",
      "Inspect roof for weather-related damage or loose shingles",
      "Verify snow-removal equipment is operational",
      "Inspect exterior lighting for early sunsets and storm seasons",
      "Check outdoor water systems and winterize as needed",
      "Inspect walkways for winter slip hazards",
      "Stockpile ice melt and snow removal supplies"
    ],
    'safety_systems': [
      "Test heating system safety controls",
      "Inspect emergency exits for winter accessibility",
      "Update winter weather emergency procedures",
      "Check that emergency supplies include winter-specific items"
    ]
  }

  seasonal_winter = {
    'building_systems': [
      "Test and tune heating systems (boilers, furnaces, radiators)",
      "Check for carbon monoxide leaks and inspect flues",
      "Inspect heating system efficiency and performance",
      "Inspect insulation, caulking, and thermal seals",
      "Check weather stripping on doors and windows",
      "Test thermostats and heating controls for proper operation",
      "Inspect pipes for proper insulation to prevent freezing",
      "Verify emergency generators and backup power systems operational"
    ],
    'outdoor_areas': [
      "Inspect gutters and downspouts for ice buildup",
      "Check roof for snow load and ice dam formation",
      "Verify snow-removal equipment is functional",
      "Inspect exterior lighting during winter conditions",
      "Check outdoor water systems remain winterized",
      "Inspect walkways for ice and snow hazards",
      "Verify ice melt supplies are stocked"
    ],
    'safety_systems': [
      "Test heating system safety controls",
      "Inspect emergency exits remain accessible during winter",
      "Review winter weather emergency procedures",
      "Check that emergency supplies include winter-specific items",
      "Test emergency lighting during short daylight hours"
    ]
  }

  seasonal_spring = {
    'outdoor_areas': [
      "Aerate, seed, and repair sports fields",
      "Inspect and repair irrigation systems",
      "Trim trees and remove fallen branches",
      "Refresh playground surfacing after winter compaction",
      "Inspect playground equipment for winter damage",
      "Repair winter damage to parking lots and sidewalks",
      "Check exterior walls and foundations for winter-related cracks",
      "Clean and inspect outdoor drainage systems"
    ],
    'building_systems': [
      "Transition HVAC from heating to cooling mode",
      "Inspect roof and gutters for winter damage",
      "Check weather seals and caulking for damage",
      "Test cooling systems before summer heat",
      "Inspect exterior paint and siding for damage"
    ],
    'pest_safety': [
      "Conduct campus-wide pest inspections and treatments",
      "Seal potential pest entry points in kitchens and storage rooms",
      "Inspect outdoor areas for pest nesting sites",
      "Review pest control procedures with staff"
    ],
    'safety_systems': [
      "Update safety equipment including first-aid kits",
      "Check AED units for battery life and functionality",
      "Inspect fire extinguishers and replace expired units",
      "Review and update emergency contact information",
      "Conduct spring safety drills"
    ]
  }

  count = 0

  # Add seasonal summer
  for category, items in seasonal_summer.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="seasonal_summer",
        category=category,
        item_description=item,
        order=order
      )
      count += 1

  # Add seasonal fall
  for category, items in seasonal_fall.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="seasonal_fall",
        category=category,
        item_description=item,
        order=order
      )
      count += 1

  # Add seasonal winter
  for category, items in seasonal_winter.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="seasonal_winter",
        category=category,
        item_description=item,
        order=order
      )
      count += 1

  # Add seasonal spring
  for category, items in seasonal_spring.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="seasonal_spring",
        category=category,
        item_description=item,
        order=order
      )
      count += 1

  return f"✅ {count} seasonal templates added!"

# ════════════════════════════════════════════════════════════════════════
# BASIC INSPECTION FUNCTIONS
# Core functions for managing inspections and facilities
# ════════════════════════════════════════════════════════════════════════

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
  try:
    return user['role'] == 'admin'
  except:
    return False

# ════════════════════════════════════════════════════════════════════════
# ASSIGNMENT FUNCTIONS
# Manage assignment of inspections to users
# ════════════════════════════════════════════════════════════════════════

@anvil.server.callable
def get_all_users():
  """Return list of (email, user_row) for dropdowns"""
  if not is_user_admin(anvil.users.get_user()):
    raise ValueError("Only administrators can list inspectors.")
  users = list(app_tables.users.search())
  return [(u['email'] or "No email", u) for u in users]

@anvil.server.callable
def assign_inspection(assigned_to, facility, inspection_type, due_date, notes=""):
  """Assign an inspection task to a user"""
  current_user = anvil.users.get_user()
  if not is_user_admin(current_user):
    raise ValueError("Only administrators can assign inspections.")

  # Validate due date is not in the past
  if due_date < datetime.date.today():
    raise Exception("Cannot assign inspection with due date in the past")

  # Create assigned inspection record
  assignment = app_tables.assigned_inspections.add_row(
    user=assigned_to,
    facility=facility,
    inspection_type=inspection_type,
    due_date=due_date,
    status='pending',
    completed=False,
    notes=notes or "",
    assigned_by=current_user,
    assigned_at=datetime.datetime.now()
  )

  return assignment

@anvil.server.callable
def get_my_assignments(user_obj):
  """Get assignments for a specific user"""
  user_obj = anvil.users.get_user()
  if not user_obj:
    return []
  assignments = list(app_tables.assigned_inspections.search(
    user=user_obj
  ))

  # Update overdue status
  today = datetime.date.today()
  for assignment in assignments:
    try:
      if assignment['status'] == 'pending' and assignment['due_date'] < today:
        assignment['status'] = 'overdue'
    except:
      pass

  return assignments

@anvil.server.callable
def get_all_assignments():
  """Get all assignments for admin dashboard"""
  current_user = anvil.users.get_user()
  if not is_user_admin(current_user):
    raise Exception("Only admins can view all assignments")

  assignments = list(app_tables.assigned_inspections.search())

  # Update overdue status
  today = datetime.date.today()
  for assignment in assignments:
    try:
      if assignment['status'] == 'pending' and assignment['due_date'] < today:
        assignment['status'] = 'overdue'
    except:
      pass

  return assignments

@anvil.server.callable
def mark_assignment_in_progress(assignment, inspection):
  """Mark an assignment as in progress"""
  assignment['status'] = 'in_progress'
  assignment['completed_inspection'] = inspection

  # Log warning if assigned user is different from inspector
  try:
    if assignment['user'] != inspection['inspector']:
      print(f"Warning: Assignment for {assignment['user']['email']} completed by {inspection['inspector']['email']}")
  except:
    pass

@anvil.server.callable
def mark_assignment_completed(assignment):
  """Mark an assignment as completed"""
  assignment['status'] = 'completed'
  assignment['completed'] = True

@anvil.server.callable
def delete_assignment(assignment):
  """Delete an assignment (admin only)"""
  current_user = anvil.users.get_user()
  if not is_user_admin(current_user):
    raise Exception("Only admins can delete assignments")

  assignment.delete()
  return "Assignment deleted"

# ════════════════════════════════════════════════════════════════════════
# INCOMPLETE INSPECTION FUNCTIONS
# Manage resuming incomplete inspections
# ════════════════════════════════════════════════════════════════════════

@anvil.server.callable
def get_incomplete_inspections(user):
  """Get all incomplete inspections for a user with item counts"""
  current_user = anvil.users.get_user()
  if not current_user:
    return []
  incomplete = list(app_tables.inspections.search(
    inspector=current_user,
    completed=False
  ))

  # Add item count to each inspection
  result = []
  for insp in incomplete:
    items_count = len(list(app_tables.inspection_items.search(inspection=insp)))

    if items_count > 0 or insp['inspection_type'] == 'post_rain' or app_tables.assigned_inspections.get(completed_inspection=insp):
      result.append({
        'inspection': insp,
        'items_saved': items_count
      })

  # Sort by most recent first
  result.sort(key=lambda x: x['inspection']['inspection_date'], reverse=True)

  return result

@anvil.server.callable
def delete_incomplete_inspection(inspection):
  """Delete an incomplete inspection and all its items"""
  from .inspection_workflow import discard_inspection_draft
  discard_inspection_draft(inspection)
  return 'Incomplete inspection deleted'

# ════════════════════════════════════════════════════════════════════════
# PHOTO FUNCTIONS
# Manage inspection photos
# ════════════════════════════════════════════════════════════════════════

@anvil.server.callable
def get_inspection_photos(inspection):
  """Return list of all photos for a given inspection"""
  items = app_tables.inspection_items.search(inspection=inspection)
  return [item['photo'] for item in items if item['photo']]