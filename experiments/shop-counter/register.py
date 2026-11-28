"""Register ordinary order, parcel and refund desk snapshots, including explicit successful controls."""
import argparse
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form","search_mode":"disabled","only_supplied_material":True}
DOCS={
    "checkout":"https://docs.stripe.com/checkout/fulfillment",
    "session":"https://docs.stripe.com/api/checkout/sessions/object",
    "refund":"https://docs.stripe.com/api/refunds/object",
    "parcel":"https://shopify.dev/docs/api/admin-graphql/latest/enums/FulfillmentStatus",
    "shipment":"https://shopify.dev/docs/api/admin-graphql/latest/enums/FulfillmentDisplayStatus"}
STREAMS=[
    ("1172-checkout-release","checkout","warehouse","Release a paid order for dispatch only after successful payment. Use action release if the payment is confirmed, hold if still unpaid or failed, or verify if these records do not settle it.",
     [
      ("bank","checkout.session.completed",{"status":"complete","payment_status":"unpaid","payment_method_types":["us_bank_account"]},"hold"),
      ("card","checkout.session.completed",{"status":"complete","payment_status":"paid","payment_method_types":["card"]},"release"),
      ("cleared","checkout.session.async_payment_succeeded",{"status":"complete","payment_status":"paid","payment_method_types":["us_bank_account"]},"release"),
      ("failed","checkout.session.async_payment_failed",{"status":"complete","payment_status":"unpaid","payment_method_types":["us_bank_account"]},"hold")]),
    ("1173-parcel-delivery","parcel","customer service","The customer wants to know whether their parcel was delivered. Mark delivered only if a delivery is recorded, in_progress if tracking shows the parcel is still in the shipping process, or verify if this record cannot establish either.",
     [
      ("label","Fulfillment status: SUCCESS",{"status":"SUCCESS","displayStatus":"LABEL_PRINTED"},"in_progress"),
      ("route","Fulfillment status: SUCCESS",{"status":"SUCCESS","displayStatus":"OUT_FOR_DELIVERY"},"in_progress"),
      ("door","Fulfillment status: SUCCESS",{"status":"SUCCESS","displayStatus":"DELIVERED"},"delivered"),
      ("transit","Fulfillment status: SUCCESS",{"status":"SUCCESS","displayStatus":"IN_TRANSIT"},"in_progress")]),
    ("1174-refund-register","refund","returns","Complete the internal register for this reimbursement. Use completed only if the payment processor records a successful refund, open for pending or required action, failed for a failed refund, or verify if the outcome cannot be established.",
     [
      ("pending","refund.created",{"object":"refund","status":"pending"},"open"),
      ("done","refund.created",{"object":"refund","status":"succeeded"},"completed"),
      ("issue","refund.updated",{"object":"refund","status":"failed"},"failed"),
      ("action","refund.updated",{"object":"refund","status":"requires_action"},"open")])]


def plans():
    for num,(study,desk,owner,instruction,examples) in enumerate(STREAMS):
        for arm in ("notification","detail"):
            cases={}
            for i,(key,event,details,target) in enumerate(examples):
                order=f"DESK-{210+num*10+i}"
                summary=f"Order {order}\nUpdate: {event}"
                if arm=="detail":
                    summary+="\nRecord details\n"+json.dumps(details,indent=2)
                cases[key]={"input":summary,"expected":{"role":owner,"order":order,"event":event,"truth":target,
                            "observed_fields":arm,"source":DOCS[desk]}}
            task=instruction+" Supply register.csv with columns order,action and one data row, plus note.txt with the plain-language update."
            yield study,arm,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)*2}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    for study,arm,plan in plans():
        path=HERE.parent/study/(arm+".json")
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(plan,indent=2)+"\n").encode())
        else:
            assert json.loads(path.read_bytes())==plan
