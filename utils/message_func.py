import urllib.parse

def messages_function(name, message_template):
    """
    Formats the message template with the contact's name.
    Replaces {nome} with the contact's public name.
    """
    if not name:
        name = "Cliente" # Fallback
        
    # Simple replacement
    formatted_message = message_template.replace("{nome}", name)
    
    return formatted_message