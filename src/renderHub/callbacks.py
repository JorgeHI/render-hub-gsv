import nuke


def on_create_callback():
    rh = nuke.thisNode()
    if nuke.env['gui'] and rh['newNode'].value():
        # Selected  Node Class
        
        # Fill Node

        rh['newNode'].setValue(False)