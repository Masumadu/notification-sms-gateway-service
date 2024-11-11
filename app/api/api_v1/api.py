from fastapi import FastAPI

from .endpoints import (
    bulk_sms_base_url,
    bulk_sms_router,
    callback_base_url,
    callback_router,
    plan_subscription_base_url,
    plan_subscription_router,
    provider_base_url,
    provider_router,
    sms_base_url,
    sms_contact_base_url,
    sms_contact_router,
    sms_delivery_report_base_url,
    sms_delivery_report_router,
    sms_group_base_url,
    sms_group_router,
    sms_plan_base_url,
    sms_plan_discount_base_url,
    sms_plan_discount_router,
    sms_plan_price_base_url,
    sms_plan_price_router,
    sms_plan_router,
    sms_route_base_url,
    sms_route_router,
    sms_router,
    sms_sender_id_base_url,
    sms_sender_id_router,
    sms_template_base_url,
    sms_template_router,
)


def init_api_v1(app: FastAPI):
    app.include_router(
        router=provider_router, tags=["SmsProvider"], prefix=provider_base_url
    )
    app.include_router(
        router=sms_route_router, tags=["SmsRoute"], prefix=sms_route_base_url
    )
    app.include_router(router=sms_router, tags=["Sms"], prefix=sms_base_url)
    app.include_router(
        router=bulk_sms_router, tags=["BulkSms"], prefix=bulk_sms_base_url
    )
    app.include_router(
        router=sms_group_router, tags=["SmsGroup"], prefix=sms_group_base_url
    )
    app.include_router(
        router=sms_template_router, tags=["SmsTemplate"], prefix=sms_template_base_url
    )
    app.include_router(
        router=sms_contact_router, tags=["SmsContact"], prefix=sms_contact_base_url
    )
    app.include_router(
        router=sms_sender_id_router, tags=["SmsSenderId"], prefix=sms_sender_id_base_url
    )
    app.include_router(
        router=sms_plan_router, tags=["SmsPlan"], prefix=sms_plan_base_url
    )
    app.include_router(
        router=sms_plan_price_router, tags=["SmsPrice"], prefix=sms_plan_price_base_url
    )
    app.include_router(
        router=sms_plan_discount_router,
        tags=["SmsDiscount"],
        prefix=sms_plan_discount_base_url,
    )
    app.include_router(
        router=plan_subscription_router,
        tags=["SmsPlanSubscription"],
        prefix=plan_subscription_base_url,
    )
    app.include_router(
        router=sms_delivery_report_router,
        tags=["SmsDeliveryReport"],
        prefix=sms_delivery_report_base_url,
    )
    app.include_router(
        router=callback_router,
        tags=["SmsCallback"],
        prefix=callback_base_url,
    )
