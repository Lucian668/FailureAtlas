import copy
import unittest
from failureatlas.codejudge import matches,verify_report


def example():
    s={"schema":"fa-code-suite-1","language":"javascript","source":"print(2)","reference":"", "mode":"expected","comparison":"tokens","atol":1e-9,"rtol":1e-6,"timeout":1500,"cases":[{"input":"", "expected":"2\n", "check":True}]}
    return {"schema":"fa-code-report-1","runtime":"browser AsyncFunction","suite":s,"results":[{"index":1,"input":"","expected":"2\n","check":True,"status":"ok","stdout":"2\n","stderr":"","duration":1.2,"verdict":"pass"}],"complete":True,"cancelled":False}


class CodeJudgeTests(unittest.TestCase):
    def test_whitespace(self):
        self.assertTrue(matches('1\ufeff2','1\u20032','tokens'))
        self.assertFalse(matches('1\x852','1 2','tokens'))
        self.assertTrue(matches('a\r\n','a\n','exact'))
        self.assertFalse(matches('a','a\n','exact'))
    def test_numeric(self):
        self.assertTrue(matches('100.1','100','numeric',0,.002))
        self.assertFalse(matches('100.3','100','numeric',0,.002))
        for v in ['Infinity','NaN','1e999','0x1']:
            self.assertFalse(matches(v,v,'numeric'))
    def test_verify(self):
        r=example();self.assertTrue(verify_report(r))
        r['results'][0]['stdout']='3';self.assertFalse(verify_report(r))
        r['results'][0]['verdict']='wrong';self.assertTrue(verify_report(r))
    def test_partial_and_tampering(self):
        for key,value in [('index',2),('expected','3'),('input','wrong'),('duration',-1),('check',False)]:
            r=example();r['results'][0][key]=value;self.assertFalse(verify_report(r))
        r=example();r['results']=[];r['complete']=False;r['cancelled']=True;self.assertTrue(verify_report(r))
    def test_reference_limit(self):
        r=example();r['suite']['mode']='reference';r['results'][0]['expected']='3';r['results'][0]['verdict']='wrong';self.assertTrue(verify_report(r))
        r['results'][0]['status']='oracle-error';r['results'][0]['verdict']='oracle-error';self.assertFalse(verify_report(r));r['results'][0]['oracleError']='runtime';self.assertTrue(verify_report(r))
