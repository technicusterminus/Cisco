import unittest
import anki_bridge as bridge


class Bridge(unittest.TestCase):
    def test_sync(self):
        changes = []

        def api(action, **params):
            if action == "findNotes":
                return [1,3] if "is:due" in params["query"] else [1,2,3,4]
            if action == "notesInfo":
                return [dict(noteId=i, tags=[bridge.TAG] if i==2 else [],
                             fields={"Front":dict(order=0,value=front)})
                        for i,front in enumerate("abcc",1)]
            self.assertEqual(params["tags"],bridge.TAG)
            changes.append((action,params["notes"]))

        cards = {"6.1":[[x,""] for x in "abc"]}
        self.assertEqual(bridge.sync(cards,api=api),({"6.1":[0]},2,0,0))
        self.assertEqual(changes,[])
        status = {"version":1,"ids":{"6.1":{"0":True,"1":False,"2":True}}}
        bridge.sync(cards,status,api)
        self.assertEqual(changes,[("addTags",[1]),("removeTags",[2])])
