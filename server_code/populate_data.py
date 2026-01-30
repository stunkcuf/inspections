import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables
import datetime

@anvil.server.callable
def populate_facilities():
  """Populate facilities table"""
  facilities_data = [
    ("NELC", "NELC"),
    ("Irrigon", "IRRIGON"),
    ("Umatilla", "UMATILLA"),
    ("Umatilla MOD", "UMATILLA_MOD"),
    ("Pine Tree", "PINETREE"),
    ("HCSR Building A", "HCSR_A"),
    ("HCSR Building B", "HCSR_B"),
    ("HCSR Building C", "HCSR_C"),
    ("HCSR Building D1 & D2", "HCSR_D"),
    ("HCSR Building E1 & E2", "HCSR_E"),
    ("CW", "CW"),
    ("DCEL", "DCEL"),
    ("HCDC", "HCDC"),
    ("Airport Way", "AIRPORT"),
    ("Main Office", "MAIN"),
    ("Annex", "ANNEX"),
    ("AOC/Bus Barn", "BUSBARN")
  ]

  for name, code in facilities_data:
    app_tables.facilities.add_row(
      name=name,
      location_code=code,
      notes=""
    )
  return "Facilities added!"

@anvil.server.callable
def populate_templates_weekly():
  """Populate weekly inspection templates"""

  weekly_building = [
    "Check HVAC units for unusual noises or temperature issues",
    "Inspect electrical panels for tripped breakers",
    "Check for water leaks in restrooms and common areas",
    "Test thermostats for proper operation",
    "Verify emergency lighting is functional"
  ]

  weekly_common = [
    "Inspect hallways for scuffed floors or lighting failures",
    "Check restrooms for leaks, clogs, or broken fixtures",
    "Test cafeteria equipment for safe operation"
  ]

  weekly_outdoor = [
    "Check playground structures for visible damage",
    "Inspect parking lot for hazards",
    "Check exterior lighting functionality"
  ]

  order = 0
  for item in weekly_building:
    app_tables.inspection_templates.add_row(
      inspection_type="weekly",
      category="building_systems",
      item_description=item,
      order=order
    )
    order += 1

  for item in weekly_common:
    app_tables.inspection_templates.add_row(
      inspection_type="weekly",
      category="common_areas",
      item_description=item,
      order=order
    )
    order += 1

  for item in weekly_outdoor:
    app_tables.inspection_templates.add_row(
      inspection_type="weekly",
      category="outdoor_areas",
      item_description=item,
      order=order
    )
    order += 1

  return "Weekly templates added!"

@anvil.server.callable
def populate_templates_monthly():
  """Populate monthly inspection templates"""

  monthly_building = [
    "Inspect HVAC units - check temperature regulation and unusual noises",
    "Replace or clean HVAC air filters",
    "Check boiler pressure levels and proper ignition",
    "Test electrical panels for overheating or loose wiring",
    "Inspect all lighting fixtures and replace burnt-out bulbs",
    "Test occupancy sensors and automated lighting controls",
    "Flush water systems to prevent sediment buildup",
    "Verify water heaters operating at correct temperature",
    "Inspect insulation around pipes and mechanical equipment",
    "Confirm thermostats and control systems are calibrated"
  ]

  monthly_classrooms = [
    "Inspect flooring for loose tiles and tripping hazards",
    "Check windows for proper opening/closing and safety latches",
    "Verify classroom lighting levels and replace flickering fixtures",
    "Inspect desks, chairs, and tables for stability and damage",
    "Test whiteboards and projectors for proper calibration",
    "Check all electrical outlets and power strips",
    "Inspect HVAC vents for blockages",
    "Ensure storage cabinets and shelving are secure and anchored",
    "Test classroom AV systems, speakers, and cables"
  ]

  monthly_common = [
    "Inspect hallways for floor damage or lighting failures",
    "Check cafeteria equipment (warmers, refrigerators, dishwashers)",
    "Inspect restrooms for leaks, clogged drains, loose fixtures, broken hand dryers",
    "Inspect outdoor lighting including walkway and parking lot fixtures",
    "Test drinking fountains for water quality and pressure",
    "Inspect stairwells for secure handrails and non-slip treads",
    "Check entryways for slipping hazards"
  ]

  monthly_outdoor = [
    "Check playground structures for loose fasteners or damaged surfaces",
    "Check playground surfacing for depth and evenness",
    "Inspect sports fields for uneven ground, drainage issues, damaged turf",
    "Inspect outdoor stairwells for secure handrails and non-slip treads",
    "Review fencing and gate integrity around playgrounds and athletic areas"
  ]

  monthly_specialized = [
    "Inspect science lab fume hoods for proper airflow",
    "Verify chemical storage cabinets are locked, labeled, and ventilated",
    "Check gas shutoff valves and emergency eyewash stations",
    "Test computer lab power supply and surge protection",
    "Inspect art studio ventilation and equipment safety guards",
    "Review kitchen appliances for temperature accuracy",
    "Verify IT closets and server rooms have adequate cooling"
  ]

  order = 0
  for item in monthly_building:
    app_tables.inspection_templates.add_row(
      inspection_type="monthly",
      category="building_systems",
      item_description=item,
      order=order
    )
    order += 1

  for item in monthly_classrooms:
    app_tables.inspection_templates.add_row(
      inspection_type="monthly",
      category="classrooms",
      item_description=item,
      order=order
    )
    order += 1

  for item in monthly_common:
    app_tables.inspection_templates.add_row(
      inspection_type="monthly",
      category="common_areas",
      item_description=item,
      order=order
    )
    order += 1

  for item in monthly_outdoor:
    app_tables.inspection_templates.add_row(
      inspection_type="monthly",
      category="outdoor_areas",
      item_description=item,
      order=order
    )
    order += 1

  for item in monthly_specialized:
    app_tables.inspection_templates.add_row(
      inspection_type="monthly",
      category="specialized_areas",
      item_description=item,
      order=order
    )
    order += 1

  return "Monthly templates added!"

@anvil.server.callable
def populate_templates_seasonal():
  """Populate seasonal inspection templates"""

  seasonal_summer = [
    "Deep clean classrooms, hallways, restrooms, and cafeterias",
    "Strip and refinish floors and perform carpet extraction",
    "Conduct full HVAC servicing (coils, filters, refrigerant, thermostats)",
    "Inspect and repair roof membranes, flashing, and drainage",
    "Reseal parking lots and repaint exterior lines",
    "Repair cracked sidewalks and exterior handrails",
    "Repaint interior walls, doors, and high-traffic areas",
    "Service playground equipment and resurface where needed"
  ]

  seasonal_fall = [
    "Test and tune heating systems (boilers, furnaces, radiators)",
    "Check for carbon monoxide leaks and inspect flues",
    "Clean gutters and downspouts to prevent blockages and ice dams",
    "Inspect roof for weather-related damage or loose shingles",
    "Replace worn weather stripping on doors and windows",
    "Inspect insulation, caulking, and thermal seals",
    "Test emergency generators and backup power systems",
    "Verify snow-removal equipment is operational",
    "Inspect exterior lighting for early sunsets and storm seasons"
  ]

  seasonal_spring = [
    "Aerate, seed, and repair sports fields",
    "Inspect and repair irrigation systems",
    "Trim trees and remove fallen branches",
    "Refresh playground surfacing after winter compaction",
    "Conduct campus-wide pest inspections and treatments",
    "Seal potential pest entry points in kitchens and storage rooms",
    "Update safety equipment including first-aid kits and AED checks",
    "Check exterior walls and foundations for winter-related cracks"
  ]

  order = 0
  for item in seasonal_summer:
    app_tables.inspection_templates.add_row(
      inspection_type="seasonal_summer",
      category="building_systems",
      item_description=item,
      order=order
    )
    order += 1

  order = 0
  for item in seasonal_fall:
    app_tables.inspection_templates.add_row(
      inspection_type="seasonal_fall",
      category="building_systems",
      item_description=item,
      order=order
    )
    order += 1

  order = 0
  for item in seasonal_spring:
    app_tables.inspection_templates.add_row(
      inspection_type="seasonal_spring",
      category="building_systems",
      item_description=item,
      order=order
    )
    order += 1

  return "Seasonal templates added!"