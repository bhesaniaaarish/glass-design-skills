"""The icons that words ask for."""
import re

ICON = [(p, i) for i, p in [line.split(' ', 1) for line in '''warning late|slow|delay|overdue|risk|alert
x-circle ^$
password \\bpin\\b|password|passcode
qr-code \\bqr\\b|scan
fingerprint biometric|face|aadhaar
wallet wallet|purse
coins token|coin|value|money|amount|refund
receipt result|receipt|credited|paid\\b|invoice|settle
arrow-u-up-left return|reject|reverse|back\\b|balance
arrows-split split|divide|sort|group
bicycle bike|courier|cycle|rider
truck \\bvan\\b|truck|lorry|deliver|freight|shipping
package locker|parcel|package|box|restock|item
moon evening|night
arrow-u-up-left reject|return|refund|undo|put back|reverse
check-circle confirm|success|done|accept|live\\b|complete|final
shield-check check|valid|verify|approv|rule|secure|safe|guard|limit|risk|fraud
magnifying-glass find|search|look|ask|query|request
key code\\b|key|secret
bank bank|finance|treasury|money
users people|customers|staff|family|team|users|patients|class
user customer|person|user|author|patient|student|sponsor
storefront shop|merchant|store|seller
device-mobile app|phone|mobile|screen
arrows-left-right switch|transfer|exchange|route
share-network network|gateway|hub|platform|service|layer|ecosystem
paper-plane-tilt send|pay|dispatch|submit|notice
database record|ledger|data|store|log
calendar-check date|day|month|when|deadline|go-live
clock time|hour|minute|wait|24
file-text file|document|report|upload|form|circular|\\boc\\b|note|list
chart-line-up growth|trend|revenue|cost|price|budget
heartbeat health|care|ward|nurse|clinic
book-open lesson|school|course|read|teach
chat-circle answer|reply|respond
tag codes
palette colou?rs?\\b
chart-bar figure|number
flag status|state|phase|step
git-branch version|branch|option|choice
gear build|make|change|config|set
target goal|aim|purpose|used
lightning instant|fast|quick|auto'''.split('\n')]]


def guess(t, default=None):
    """The icon that the words ask for, or nothing."""
    t = str(t).lower().replace('*', '')
    for p, i in ICON:
        if i != 'x-circle' and re.search(p, t): return i
    return default
