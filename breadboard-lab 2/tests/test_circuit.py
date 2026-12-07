import unittest
from circuit import check_circuit, node


def part(id, kind, a, b, confirmed=True):
    return {"id": id, "kind": kind, "confirmed": confirmed,
            "pins": [{"name": "1", "hole": a}, {"name": "2", "hole": b}]}


class CircuitTests(unittest.TestCase):
    def test_strips_and_center_gap(self):
        self.assertEqual(node("A10"), node("E10"))
        self.assertNotEqual(node("E10"), node("F10"))
        self.assertNotEqual(node("A10"), node("A11"))

    def test_split_rails(self):
        self.assertNotEqual(node("L+15"), node("L+16"))
        self.assertEqual(node("L+15", False), node("L+16", False))

    def test_short_through_multiple_jumpers(self):
        data={"components":[part("W1","Jumper","L+1","A5"),part("W2","Jumper","B5","L-1")],
              "reference":{"power":{"vcc":"L+1","gnd":"L-1"}}}
        issues=check_circuit(data)["issues"]
        self.assertEqual({i['id'] for i in issues if i['type']=='short'}, {'W1','W2'})

    def test_unconfirmed_wire_cannot_trigger_short(self):
        d=check_circuit({"components":[part("W1","Jumper","L+1","L-1",False)],"reference":{"power":{"vcc":"L+1","gnd":"L-1"}}})
        self.assertFalse(d['issues']);self.assertEqual(d['pending'],['W1']);self.assertEqual(d['status'],'incomplete')

    def test_resistor_does_not_merge_nodes(self):
        d=check_circuit({"components":[part("R1","Resistor","L+1","L-1")],"reference":{"power":{"vcc":"L+1","gnd":"L-1"}}})
        self.assertFalse(any(i['type']=='short' for i in d['issues']))

    def test_equivalent_reference_holes(self):
        d=check_circuit({"components":[part("W1","Jumper","A10","G12")],"reference":{"components":[part("W1","Jumper","F12","E10")]}})
        self.assertFalse(d['issues'])

    def test_wrong_connection(self):
        d=check_circuit({"components":[part("W1","Jumper","A10","G13")],"reference":{"components":[part("W1","Jumper","A10","G12")]}})
        self.assertEqual(d['issues'][0]['type'],'wrong_connection')

    def test_invalid_hole_rejected(self):
        with self.assertRaises(ValueError):node('A31')

    def test_missing_reference_component(self):
        d=check_circuit({"components":[],"reference":{"components":[part('R1','Resistor','A1','A2')]}})
        self.assertEqual(d['issues'][0]['type'],'missing')

    def test_polarity_preserved(self):
        a=part('LED1','LED','A10','A11');a['pins'][0]['name']='anode';a['pins'][1]['name']='cathode'
        b=part('LED1','LED','A11','A10');b['pins'][0]['name']='anode';b['pins'][1]['name']='cathode'
        d=check_circuit({'components':[a],'reference':{'components':[b]}})
        self.assertEqual(d['issues'][0]['type'],'wrong_connection')

if __name__=='__main__':unittest.main()
