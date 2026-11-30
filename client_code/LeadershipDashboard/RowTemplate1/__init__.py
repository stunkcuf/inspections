from ._anvil_designer import RowTemplate1Template
from anvil import *
import anvil.tables as tables
from anvil.tables import app_tables
import anvil.users
import anvil.server

class RowTemplate1(RowTemplate1Template):
  def __init__(self, **properties):
    self.init_components(**properties)
    self.item = properties.get('item')

    # Check if current user is admin
    current_user = anvil.users.get_user()
    is_admin = False
    if current_user:
      try:
        is_admin = current_user['role'] == 'admin'
      except:
        is_admin = False

        # Show/hide delete button based on admin status
    if hasattr(self, 'delete_button'):
      self.delete_button.visible = is_admin

    if self.item:
      try:
        # Try to access the data
        facility_name = self.item['facility']['name']
        if self.item['building']:
          facility_name = f"{facility_name} · {self.item['building']}"
        inspection_type = ('Post-Rain Building Inspection' if self.item['inspection_type'] == 'post_rain'
                           else self.item['inspection_type'].replace('_', ' ').title())
        inspection_date = self.item['inspection_date'].strftime('%Y-%m-%d') if self.item['inspection_date'] else 'N/A'

        # Count items
        items_count = len(list(app_tables.inspection_items.search(inspection=self.item)))

        # Set labels
        self.facility_label.text = facility_name
        self.inspection_type_label.text = inspection_type
        self.date_label.text = inspection_date
        self.items_count_label.text = f"{items_count} items"

      except Exception as e:
        # If record is deleted, hide this row
        print(f"RowTemplate1 error: {e}")
        self.visible = False

  @handle("delete_button", "click")
  def delete_button_click(self, **event_args):
    """Delete this inspection (admin only)"""
    # Confirm deletion
    if confirm(f"Are you sure you want to delete this inspection?\n\nThis will also delete all {self.items_count_label.text}.\n\nThis cannot be undone."):
      try:
        # Delete from server
        anvil.server.call('delete_inspection', self.item)

        # Remove from display
        self.remove_from_parent()

        Notification("🗑️ Inspection deleted").show()
      except Exception as e:
        alert(f"Error deleting inspection: {e}")