"""live.py - the Eventstream (one door for the machine, one table behind it) and the alert (Activator). live.py <email> [stop]"""
import base64, json, os, sys, time, uuid
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import fab, kql
WS = fab.IDS["workspace"]; NS = uuid.UUID("51515151-2026-5122-8515-515127122026"); gid = lambda s: str(uuid.uuid5(NS, s)); b64 = lambda o: base64.b64encode(json.dumps(o, indent=1).encode()).decode()
MAIL = sys.argv[1]; ON = "stop" not in sys.argv
def stream():
    st = "ES_Factory-stream"
    t = {"sources": [{"name": "machine", "type": "CustomEndpoint", "properties": {}}],
         "destinations": [{"name": "live_table", "type": "Eventhouse", "properties": {"dataIngestionMode": "ProcessedIngestion", "workspaceId": WS, "itemId": fab.IDS["kqldb"], "databaseName": "EH_Factory", "tableName": "compressor_live", "inputSerialization": {"type": "Json", "properties": {"encoding": "UTF8"}}}, "inputNodes": [{"name": st}]}],
         "operators": [], "streams": [{"name": st, "type": "DefaultStream", "properties": {}, "inputNodes": [{"name": "machine"}]}], "compatibilityLevel": "1.0"}
    i, how, s, b, _ = fab.upsert("ES_Factory", "Eventstream", parts=[{"path": "eventstream.json", "payload": b64(t), "payloadType": "InlineBase64"}], desc="Factory floor: readings as they arrive."); print("eventstream", how, s, i if s < 400 else b); fab.IDS["eventstream"] = i; fab.save_ids()
    for _ in range(30):
        time.sleep(6); s, b, _h = fab.call("GET", fab.FAB + "workspaces/%s/eventstreams/%s/topology" % (WS, i)); x = {n["name"]: n.get("status") for k in ("sources", "destinations", "streams") for n in b.get(k, [])} if isinstance(b, dict) else {}
        if x and all(v == "Running" for v in x.values()): break
    print("parts", x)
def alert():
    P = {"parentContainer": {"targetUniqueIdentifier": gid("box")}}
    step = lambda name, rows: {"name": name, "id": gid("step " + name), "rows": rows}; ref = lambda e: [{"name": "entityId", "type": "string", "value": e}]; arr = lambda n, *v: {"name": n, "type": "array", "values": [{"type": "string", "value": x} for x in v]}
    event = {"templateId": "SourceEvent", "templateVersion": "1.1", "steps": [step("SourceEventStep", [{"name": "SourceSelector", "kind": "SourceReference", "arguments": ref(gid("query"))}])]}
    rule = {"templateId": "EventTrigger", "templateVersion": "1.1", "steps": [
        step("FieldsDefaultsStep", [{"name": "EventSelector", "kind": "Event", "arguments": [{"kind": "EventReference", "type": "complex", "arguments": ref(gid("event")), "name": "event"}]}]),
        step("EventDetectStep", [{"name": "OnEveryValue", "kind": "OnEveryValue", "arguments": []}]),
        step("ActStep", [{"name": "EmailBinding", "kind": "EmailMessage", "arguments": [{"name": "messageLocale", "type": "string", "value": "en-us"}, arr("sentTo", MAIL), arr("copyTo"), arr("bCCTo"), arr("subject", "Compressor: 15 minutes without a rest"), arr("headline", "The compressor has worked 15 minutes without a rest"),
              arr("optionalMessage", "A healthy one works about 2 minutes, then rests. Check for an air leak. Replayed readings of 15 July 2020."), arr("additionalInformation")]}])]}
    E = [{"uniqueIdentifier": gid("box"), "payload": {"name": "No Rest", "type": "kqlQueries"}, "type": "container-v1"},
         {"uniqueIdentifier": gid("query"), "payload": {"name": "Compressor without a rest", "runSettings": {"isStopped": not ON, "executionIntervalInSeconds": 60}, "query": {"queryString": "RestAlert(15.0)"}, "eventhouseItem": {"itemId": fab.IDS["kqldb"], "workspaceId": WS, "itemType": "KustoDatabase"}, "queryParameters": [], "metadata": {"workspaceId": WS, "measureName": "", "querySetId": "", "queryId": ""}, **P}, "type": "kqlSource-v1"},
         {"uniqueIdentifier": gid("event"), "payload": {"name": "Passed 15 minutes", **P, "definition": {"type": "Event", "instance": json.dumps(event)}}, "type": "timeSeriesView-v1"},
         {"uniqueIdentifier": gid("rule"), "payload": {"name": "Compressor cannot rest", **P, "definition": {"type": "Rule", "instance": json.dumps(rule), "settings": {"shouldRun": ON, "shouldApplyRuleOnUpdate": False}}}, "type": "timeSeriesView-v1"}]
    i, how, s, b, _ = fab.upsert("ACT_Factory", "Reflex", parts=[{"path": "ReflexEntities.json", "payload": b64(E), "payloadType": "InlineBase64"}], desc="Factory floor: alerts."); print("alert", how, s, i if s < 400 else str(b)[:1500], "on" if ON else "off"); fab.IDS["activator"] = i; fab.save_ids()
    s, b = fab.lro(*fab.call("POST", fab.FAB + "workspaces/%s/items/%s/getDefinition" % (WS, i)))
    for p in b.get("definition", {}).get("parts", []):
        if p["path"] == "ReflexEntities.json": x = json.loads(base64.b64decode(p["payload"])); print("read back", len(x), [e["type"] for e in x], json.dumps([e["payload"] for e in x if e["type"] == "kqlSource-v1"])[:900])
if ON: stream()
alert()
