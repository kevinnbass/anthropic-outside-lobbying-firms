"""Small helpers of the count programs: tables, rounding, blocks of text."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from io import StringIO


def need(ok, why):
    if not ok:
        raise ValueError(why)


def rows(data):
    csv.field_size_limit(10**9)
    return list(csv.DictReader(StringIO(data.decode("utf-8")), delimiter="\t", quoting=csv.QUOTE_NONE))


def fixed(value, step):
    return Decimal(value).quantize(Decimal(step), ROUND_HALF_UP)


def billion(value):
    return f"${fixed(Decimal(value) / 10**9, '.1')} billion"


def million(value):
    return f"${fixed(Decimal(value) / 10**6, '1')} million"


def text(words, after, sizes=(84, 76), weight="regular", color="ink", lines=1, face="sans"):
    return dict(kind="text", text=words, face=face, weight=weight, color=color, sizes=list(sizes), lines=lines, after=after)


def rule(after):
    return dict(kind="rule", after=after)
