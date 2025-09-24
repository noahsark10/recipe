from rest_framework.authentication import TokenAuthentication
from django.utils.deprecation import MiddlewareMixin

class TokenAuthMiddleware(MiddlewareMixin):
    def __init__(self, get_response=None):
        self.get_response = get_response
        self.auth = TokenAuthentication()
        super().__init__(get_response)

    def __call__(self, request):
        try:
            user_auth_tuple = self.auth.authenticate(request)
            if user_auth_tuple is not None:
                request.user, request.auth = user_auth_tuple
        except Exception:
            pass
        return self.get_response(request)
