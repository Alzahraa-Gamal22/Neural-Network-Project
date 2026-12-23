"""Human-readable intent formatting and descriptions for the 77 banking intents."""

from __future__ import annotations

_ACRONYM_MAP = {
    "atm": "ATM",
    "pin": "PIN",
    "visa": "Visa",
    "mastercard": "Mastercard",
    "apple": "Apple",
    "google": "Google",
}

INTENT_DESCRIPTIONS: dict[str, str] = {
    "Refund_not_showing_up": (
        "The customer is expecting a refund that has not yet appeared in their account balance or transaction history."
    ),
    "activate_my_card": (
        "The customer wants to activate a newly received or issued payment card so it is ready for use."
    ),
    "age_limit": (
        "The customer is asking about minimum age requirements or eligibility rules for opening or using an account."
    ),
    "apple_pay_or_google_pay": (
        "The customer needs help adding, configuring, or paying with their card through Apple Pay or Google Pay."
    ),
    "atm_support": (
        "The customer is inquiring about ATM compatibility, availability, or general support for using their card at an ATM."
    ),
    "automatic_top_up": (
        "The customer wants to set up, modify, or troubleshoot recurring automatic account top-ups."
    ),
    "balance_not_updated_after_bank_transfer": (
        "The customer completed an incoming bank transfer, but their available account balance has not updated yet."
    ),
    "balance_not_updated_after_cheque_or_cash_deposit": (
        "The customer deposited cash or a cheque, and the funds are not yet reflected in their account balance."
    ),
    "beneficiary_not_allowed": (
        "The customer is unable to send funds because the recipient or beneficiary account is restricted or unsupported."
    ),
    "cancel_transfer": (
        "The customer wants to stop, reverse, or cancel a bank transfer they initiated."
    ),
    "card_about_to_expire": (
        "The customer's payment card is nearing its expiration date and they need guidance on renewal or replacement."
    ),
    "card_acceptance": (
        "The customer is asking where their card is accepted, including specific merchants, regions, or payment types."
    ),
    "card_arrival": (
        "The customer is checking on a physical card they ordered that has not arrived yet."
    ),
    "card_delivery_estimate": (
        "The customer wants to know the expected shipping timeframe or tracking status for card delivery."
    ),
    "card_linking": (
        "The customer is trying to link an existing or new card to their banking app or account."
    ),
    "card_not_working": (
        "The customer's physical card is malfunctioning or failing during general point-of-sale or online use."
    ),
    "card_payment_fee_charged": (
        "The customer noticed an unexpected fee on a card purchase and wants to know why it was applied."
    ),
    "card_payment_not_recognised": (
        "The customer sees an unfamiliar or unauthorized card transaction on their statement."
    ),
    "card_payment_wrong_exchange_rate": (
        "The customer believes an incorrect currency exchange rate was applied to a card payment."
    ),
    "card_swallowed": (
        "An ATM retained or swallowed the customer's physical card during a transaction."
    ),
    "cash_withdrawal_charge": (
        "The customer is questioning a fee or surcharge applied to an ATM cash withdrawal."
    ),
    "cash_withdrawal_not_recognised": (
        "The customer spotted an ATM cash withdrawal on their account that they do not recognize."
    ),
    "change_pin": (
        "The customer wants to update or reset their card's Personal Identification Number (PIN)."
    ),
    "compromised_card": (
        "The customer suspects their card details have been exposed, skimmed, or compromised for fraud."
    ),
    "contactless_not_working": (
        "The customer's tap-to-pay or contactless card functionality is failing at payment terminals."
    ),
    "country_support": (
        "The customer is asking which countries or regions are supported for opening or using an account."
    ),
    "declined_card_payment": (
        "A card purchase was rejected at checkout and the customer wants to know why or how to resolve it."
    ),
    "declined_cash_withdrawal": (
        "The customer tried to withdraw cash from an ATM, but the withdrawal was declined."
    ),
    "declined_transfer": (
        "An outgoing or incoming transfer attempt was rejected or blocked before completion."
    ),
    "direct_debit_payment_not_recognised": (
        "The customer sees an unfamiliar direct debit charge and wants to investigate or dispute it."
    ),
    "disposable_card_limits": (
        "The customer is asking about usage caps, creation limits, or spending restrictions on disposable virtual cards."
    ),
    "edit_personal_details": (
        "The customer wants to update their personal profile information such as address, email, phone number, or name."
    ),
    "exchange_charge": (
        "The customer is asking about fees or markups charged when converting between currencies."
    ),
    "exchange_rate": (
        "The customer wants to know current foreign exchange rates or how conversion rates are calculated."
    ),
    "exchange_via_app": (
        "The customer needs help converting funds between currencies directly inside the banking app."
    ),
    "extra_charge_on_statement": (
        "The customer noticed an additional or unexplained fee listed on their account statement."
    ),
    "failed_transfer": (
        "A money transfer failed to process and the customer needs help resolving the issue."
    ),
    "fiat_currency_support": (
        "The customer is asking which traditional (fiat) currencies can be held, sent, or exchanged in the account."
    ),
    "get_disposable_virtual_card": (
        "The customer wants to generate a single-use or disposable virtual card for secure online payments."
    ),
    "get_physical_card": (
        "The customer wants to know how to obtain a physical payment card for their account."
    ),
    "getting_spare_card": (
        "The customer wants to request an additional or backup card linked to their account."
    ),
    "getting_virtual_card": (
        "The customer wants to create or obtain a standard virtual card for digital transactions."
    ),
    "lost_or_stolen_card": (
        "The customer's physical card is lost or stolen and they need to freeze, block, or replace it immediately."
    ),
    "lost_or_stolen_phone": (
        "The customer lost their mobile device and needs to secure their banking app and account access."
    ),
    "order_physical_card": (
        "The customer is trying to place an order for a physical card or complete the ordering process."
    ),
    "passcode_forgotten": (
        "The customer forgot their app login passcode or PIN and needs to recover or reset access."
    ),
    "pending_card_payment": (
        "A card transaction is still showing as pending and the customer wants to know when it will settle."
    ),
    "pending_cash_withdrawal": (
        "An ATM withdrawal remains in a pending state and has not finalized on the account."
    ),
    "pending_top_up": (
        "Funds added via top-up are still pending and have not yet cleared into the available balance."
    ),
    "pending_transfer": (
        "A bank transfer is still processing in a pending state and has not completed yet."
    ),
    "pin_blocked": (
        "The customer's card PIN has been locked after too many incorrect attempts and needs to be unblocked."
    ),
    "receiving_money": (
        "The customer is asking how to receive payments, share account details, or accept incoming funds."
    ),
    "request_refund": (
        "The customer wants to initiate a refund or chargeback for a purchase or disputed payment."
    ),
    "reverted_card_payment?": (
        "A card payment was reversed or reverted, and the customer wants clarification on why it happened."
    ),
    "supported_cards_and_currencies": (
        "The customer is asking which external card types and currencies are supported for payments or top-ups."
    ),
    "terminate_account": (
        "The customer wants to permanently close or delete their banking account."
    ),
    "top_up_by_bank_transfer_charge": (
        "The customer is asking whether fees apply when topping up their account via bank transfer."
    ),
    "top_up_by_card_charge": (
        "The customer is asking about fees charged when adding money using another debit or credit card."
    ),
    "top_up_by_cash_or_cheque": (
        "The customer wants to know if and how they can add funds to their account using cash or a cheque."
    ),
    "top_up_failed": (
        "An attempt to add funds to the account failed and the customer needs help completing the top-up."
    ),
    "top_up_limits": (
        "The customer is asking about minimum or maximum deposit limits when topping up their account."
    ),
    "top_up_reverted": (
        "A completed or attempted account top-up was reversed or returned to the funding source."
    ),
    "topping_up_by_card": (
        "The customer wants instructions or assistance for adding money to their account using a card."
    ),
    "transaction_charged_twice": (
        "The customer appears to have been billed twice for the same purchase and wants the duplicate resolved."
    ),
    "transfer_fee_charged": (
        "The customer noticed a fee on a money transfer and wants an explanation of the charge."
    ),
    "transfer_into_account": (
        "The customer needs instructions or details to transfer funds into their account from another bank."
    ),
    "transfer_not_received_by_recipient": (
        "The customer sent a transfer, but the intended recipient has not received the money yet."
    ),
    "transfer_timing": (
        "The customer wants to know how long a bank transfer takes to arrive and settle."
    ),
    "unable_to_verify_identity": (
        "The customer is experiencing errors or rejections while trying to complete identity verification."
    ),
    "verify_my_identity": (
        "The customer wants to submit documents or complete the Know Your Customer (KYC) identity check."
    ),
    "verify_source_of_funds": (
        "The customer was asked to provide documentation confirming the origin of their deposited funds."
    ),
    "verify_top_up": (
        "The customer needs to verify or authorize a card or bank top-up with a security code or confirmation."
    ),
    "virtual_card_not_working": (
        "The customer's virtual card is being declined or failing during online or digital wallet payments."
    ),
    "visa_or_mastercard": (
        "The customer is asking whether their issued card is on the Visa or Mastercard network or if they can choose."
    ),
    "why_verify_identity": (
        "The customer wants to understand why identity verification is required before using account features."
    ),
    "wrong_amount_of_cash_received": (
        "An ATM dispensed less or a different amount of cash than what was requested and debited."
    ),
    "wrong_exchange_rate_for_cash_withdrawal": (
        "The customer believes an unfair or incorrect exchange rate was applied to a foreign ATM withdrawal."
    ),
}


def format_intent_label(raw_intent: str) -> str:
    """Convert a snake_case intent identifier into a clean display title."""
    cleaned = raw_intent.strip().rstrip("?")
    words = [w for w in cleaned.split("_") if w]
    formatted = []
    for word in words:
        lower = word.lower()
        formatted.append(_ACRONYM_MAP.get(lower, word.capitalize()))
    return " ".join(formatted)


def get_intent_description(raw_intent: str) -> str:
    """Return a concise customer-facing explanation for a predicted intent."""
    if raw_intent in INTENT_DESCRIPTIONS:
        return INTENT_DESCRIPTIONS[raw_intent]
    display_name = format_intent_label(raw_intent).lower()
    return f"The inquiry relates to {display_name} within the customer's banking account."
