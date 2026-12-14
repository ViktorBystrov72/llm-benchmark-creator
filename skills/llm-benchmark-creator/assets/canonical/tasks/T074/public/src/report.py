# coding: utf-8
from .exposition import load
from .histogram import summarize


def report(folder):
    return {"coverage":[],"streams":[],"overall":summarize([])}
