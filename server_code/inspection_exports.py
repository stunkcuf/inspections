"""Export completed inspection results for tabular transfer."""

import anvil.server
import anvil.users
from anvil.tables import app_tables

from .asset_csv import csv_download
from .inspection_workflow import OPTIONS
from .finding_notes import unpack_finding


@anvil.server.callable
def export_inspections_csv(facility=None, facility_id=None):
  user = anvil.users.get_user()
  if not user:
    raise ValueError('Sign in to export inspection records.')
  criteria = {'completed': True}
  if user['role'] != 'admin':
    criteria['inspector'] = user
  if facility_id:
    facility = app_tables.facilities.get_by_id(facility_id)
    if not facility:
      raise ValueError('This facility is no longer available.')
  if facility:
    criteria['facility'] = facility
  names = {key: label for label, key in OPTIONS}
  rows = []
  for inspection in app_tables.inspections.search(**criteria):
    inspector = inspection['inspector']
    site = inspection['facility']
    for result in app_tables.inspection_items.search(inspection=inspection):
      template = result['template_item']
      if not template or not result['status']:
        continue
      details = (unpack_finding(result['notes']) if inspection['inspection_type'] == 'post_rain'
                 else {'notes': result['notes'], 'location': '', 'severity': '', 'follow_up': ''})
      rows.append((
        inspection.get_id(), site['name'] if site else '',
        inspection['inspection_date'], (inspector['name'] or inspector['email']) if inspector else '',
        names.get(inspection['inspection_type'], inspection['inspection_type']),
        template['category'], template['item_description'], result['status'],
        details['location'], details['severity'], details['notes'], details['follow_up'],
        result['photo'].name if result['photo'] else '', result['resolved'], result['resolution_notes'],
      ))
  return csv_download('inspections.csv', (
    'Inspection ID', 'Facility', 'Inspection Date', 'Inspector', 'Inspection Type',
    'Section', 'Item', 'Status', 'Location', 'Severity', 'Notes', 'Work Order or Follow-up',
    'Photo Filename', 'Resolved', 'Resolution Notes'
  ), rows, separator_line=True)
