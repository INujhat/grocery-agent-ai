"""Safe routing layer added to original chat without rewriting its scanner or inventory."""
from __future__ import annotations
from chat_assistant import handle_message as original_chat
from ollama_agent import classify, grounded_inventory_summary, grounded_llm_answer, OllamaUnavailable
from shopping_db import add_need, remove_need, list_needs
from store_optimizer import load_catalog, compare_plans
import inventory
from pathlib import Path

CATALOG = Path(__file__).with_name('store_catalog_DEMO.csv')


def smart_handle_message(text, pending=None):
    """Return original chat's dict structure. Preserve legacy inventory commands."""
    message = str(text).strip()
    if not message:
        return original_chat(text, pending=pending)
    # If the existing assistant is resolving ambiguity, let it finish that turn.
    if pending:
        return original_chat(text, pending=pending)
    try:
        intent = classify(message)
    except (OllamaUnavailable, OSError):
        return original_chat(text, pending=pending)
    kind = intent.get('intent')
    if kind == 'inventory_question':
        try:
            items = inventory.list_items()
            # Empty stock is a deterministic fact. Do not ask the model to invent groceries.
            if not items:
                reply = 'Your pantry is empty right now. Scan a receipt to add groceries. Your shopping list is separate from your pantry.'
            else:
                reply = grounded_llm_answer(message, items)
        except (OllamaUnavailable, OSError):
            reply = grounded_inventory_summary(inventory.list_items(), message)
        return {'reply': reply, 'pending': None, 'changed': False, 'action': 'inventory_read'}
    if kind == 'shopping_add':
        try:
            add_need(intent['item'], intent['quantity'], intent.get('unit') or '')
        except (ValueError, TypeError, KeyError):
            reply = 'Could you specify one item and its quantity?'
        else:
            reply = f"Added {intent['quantity']:g} {intent.get('unit') or 'units'} of {intent['item']} to your shopping list. Open Shopping Plan to compare stores."
        return {'reply': reply, 'pending': None, 'changed': False, 'action': 'shopping'}
    if kind == 'shopping_remove':
        remove_need(intent['item'])
        return {'reply': f"Removed {intent['item']} from your shopping list.", 'pending': None, 'changed': False, 'action': 'shopping'}
    if kind == 'shopping_view':
        needs = list_needs()
        reply = ('Your shopping list:\n' + '\n'.join(f'• {n.item}: {n.quantity:g} {n.unit}' for n in needs)) if needs else 'Your shopping list is empty.'
        return {'reply': reply, 'pending': None, 'changed': False, 'action': 'shopping'}
    if kind == 'shopping_compare':
        offers = load_catalog(CATALOG.read_bytes())
        needs = list_needs()
        result = compare_plans(needs, offers, extra_stop_cost=2)
        cheap = result.get('cheapest')
        if not needs:
            reply = 'Add groceries to your shopping list first, then I can compare example store prices.'
        elif not cheap:
            reply = 'The sample catalog does not contain every item on your list. See Shopping Plan for the unmatched items.'
        else:
            stores = ', '.join(cheap.stores)
            reply = f'With **fictional sample prices**, the least expensive basket is **${cheap.subtotal:.2f}** from {stores}. Open Shopping Plan for the full comparison. These are not live store prices or confirmed availability.'
        return {'reply': reply, 'pending': None, 'changed': False, 'action': 'shopping'}
    # All changes to inventory are still executed using the original validated rules.
    # This retains built-in pending confirmations, duplicate checks and Undo support.
    if kind == 'inventory_change':
        command = intent.get('inventory_command') or message
        return original_chat(command, pending=pending)
    # Respond conversationally, with authoritative facts sourced only from SQLite.
    try:
        reply = grounded_llm_answer(message, inventory.list_items())
        return {'reply': reply, 'pending': None, 'changed': False, 'action': 'ai_chat'}
    except (OllamaUnavailable, OSError):
        return original_chat(text, pending=pending)
