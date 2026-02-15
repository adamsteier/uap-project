"""Payment service exceptions."""


class PaymentError(Exception):
    """Base payment error."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class PaymentHoldError(PaymentError):
    """Failed to create a payment hold."""
    pass


class PaymentCaptureError(PaymentError):
    """Failed to capture a held payment."""
    pass
