from ._anvil_designer import RowTemplate2Template
from anvil import *
import anvil.server

class RowTemplate2(RowTemplate2Template):
  def __init__(self, **properties):
    self.init_components(**properties)
    self.item = properties.get('item')

    current_user = anvil.users.get_user()
    is_admin = current_user and current_user['role'] == 'admin'

    if hasattr(self, 'resolve_button'):
      self.resolve_button.visible = is_admin

      # Show photo button only if admin and photo might exist
    if hasattr(self, 'view_photos_button'):
      self.view_photos_button.visible = is_admin

    if self.item:
      try:
        self.facility_label.text = self.item['inspection']['facility']['name']
        self.item_label.text = self.item['template_item']['item_description']
        status = self.item['status'].replace('_', ' ').title()
        self.status_label.text = status
        self.notes_label.text = self.item['notes'] or 'No notes'

        if self.item['status'] == 'urgent':
          self.status_label.foreground = "#ef4444"
          self.status_label.bold = True
        elif self.item['status'] == 'needs_attention':
          self.status_label.foreground = "#f59e0b"
          self.status_label.bold = True
        else:
          self.status_label.foreground = "#10b981"
      except:
        self.visible = False

  def resolve_button_click(self, **event_args):
    user = anvil.users.get_user()
    if not user:
      alert("You must be logged in")
      return

    notes_box = TextBox(placeholder="Enter resolution notes (e.g., Work order #1234)", width=400)
    result = alert(notes_box, title="Resolve Issue", buttons=[("Cancel", False), ("Resolve", True)])

    if result:
      anvil.server.call('resolve_inspection_item', self.item, user, notes_box.text or "Resolved without notes")
      self.remove_from_parent()
      Notification("✅ Item resolved").show()

  def view_photos_button_click(self, **event_args):
    photos = anvil.server.call('get_inspection_photos', self.item['inspection'])
    if not photos:
      Notification("No photos for this inspection", style="info").show()
      return

    content = ColumnPanel()
    for photo in photos:
      img = Image(source=photo, display_mode='scale_to_fit', height=480)
      content.add_component(img)

    alert(content, title="Inspection Photos", large=True, dismissible=True)