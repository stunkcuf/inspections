from ._anvil_designer import RowTemplate2Template
from anvil import *
import anvil.users
import anvil.server

class RowTemplate2(RowTemplate2Template):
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

    # Show/hide resolve button based on admin status
    if hasattr(self, 'resolve_button'):
      self.resolve_button.visible = is_admin

    if self.item:
      try:
        # Get data from inspection item
        facility_name = self.item['inspection']['facility']['name']
        item_description = self.item['template_item']['item_description']
        status = self.item['status'].replace('_', ' ').title()
        notes = self.item['notes'] or 'No notes'

        # Set labels with correct names
        self.facility_label.text = facility_name
        self.item_label.text = item_description
        self.status_label.text = status
        self.notes_label.text = notes

        # Show photo if exists
        if hasattr(self, 'photo_image'):
          if self.item['photo']:
            self.photo_image.source = self.item['photo']
            self.photo_image.visible = True
          else:
            self.photo_image.visible = False

        # Color code the status
        if self.item['status'] == 'urgent':
          self.status_label.foreground = "#ef4444"
          self.status_label.bold = True
        elif self.item['status'] == 'needs_attention':
          self.status_label.foreground = "#f59e0b"
          self.status_label.bold = True
        else:
          self.status_label.foreground = "#10b981"

      except Exception as e:
        print(f"RowTemplate2 error: {e}")
        self.visible = False

  @handle("resolve_button", "click")
  def resolve_button_click(self, **event_args):
    """Mark this item as resolved"""
    # Get current user
    user = anvil.users.get_user()

    if not user:
      alert("You must be logged in to resolve items")
      return

    # Ask for confirmation and resolution notes
    notes_box = TextBox(placeholder="Enter resolution notes (e.g., 'Work order #1234 created')", width=400)

    result = alert(
      content=notes_box,
      title="Resolve Issue - Add Notes",
      buttons=[("Cancel", False), ("Resolve", True)]
    )

    if result:
      # Get the notes text
      resolution_notes = notes_box.text or "Resolved without notes"

      # Mark as resolved
      anvil.server.call('resolve_inspection_item', self.item, user, resolution_notes)

      # Remove this row from display
      self.remove_from_parent()

      Notification("✅ Item marked as resolved and removed from list").show()