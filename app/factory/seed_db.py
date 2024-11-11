from app.constants import SmsProviderEnum
from app.core.database import get_db_session
from app.models import SmsProviderModel

NETWORK_CODES = {
    SmsProviderEnum.vodafone.value: ["020", "050"],
    SmsProviderEnum.mtn.value: ["024", "025", "029", "053", "054", "055", "059"],
    SmsProviderEnum.airtel_tigo.value: ["026", "027", "056", "057"],
}


def seed_provider_codes(db_session):
    for provider, codes in NETWORK_CODES.items():
        for code in codes:
            if not SmsProviderModel.get_provider_code(code):
                db_session.add(SmsProviderModel(provider=provider, code=code))
                db_session.commit()
    return None


def run_seed():
    with get_db_session() as db_session:
        seed_provider_codes(db_session)
    return None
