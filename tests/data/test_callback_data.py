class SmsCallbackTestData:
    def wirepick(self, msg_id):
        return {"message_id": msg_id, "status": "delivered"}

    def npontu(self, msg_id):
        return {"message_id": msg_id, "status": "delivered"}
