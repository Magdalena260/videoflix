from django.contrib.auth.tokens import PasswordResetTokenGenerator


class AccountActivationTokenGenerator(PasswordResetTokenGenerator):
    """Generate secure tokens for account activation."""

    def _make_hash_value(self, user, timestamp):
        """Build the hash value from the current user state."""
        return (
            f"{user.pk}{timestamp}{user.is_active}"
            f"{user.password}{user.email}"
        )


account_activation_token = AccountActivationTokenGenerator()
