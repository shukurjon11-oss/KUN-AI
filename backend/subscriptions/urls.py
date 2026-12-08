from django.urls import path

from .views import CancelPaymentView, CheckoutView, MySubscriptionView, PlanListView

urlpatterns = [
    path("plans/", PlanListView.as_view(), name="plan-list"),
    path("me/", MySubscriptionView.as_view(), name="my-subscription"),
    path("checkout/", CheckoutView.as_view(), name="checkout"),
    path("payments/<int:payment_id>/cancel/", CancelPaymentView.as_view(), name="cancel-payment"),
]
