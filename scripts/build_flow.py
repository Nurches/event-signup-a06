# Generates lowcode/userdir/flows.json (Node-RED flow). Kept for reproducibility.
import json, sys
TAB="tab_signup"
L="[A-Za-zÀ-ÖØ-öø-ɏЀ-ҁҊ-ӿ]"  # same class as code-based after fix R4
nodes=[]
def n(id,type,x,y,wires=None,**kw):
    d={"id":id,"type":type,"z":TAB,"x":x,"y":y}
    if wires is not None: d["wires"]=wires
    d.update(kw); nodes.append(d); return d
def setrule(prop,expr,tot="jsonata",pt="msg"):
    return {"t":"set","p":prop,"pt":pt,"to":expr,"tot":tot}
def fail_node(id,y,code,status,message,extra=""):
    payload='{"ok": false, "code": "%s", "message": %s%s}'%(code,message,extra)
    n(id,"change",1050,y,[["lout"]],name=code,rules=[setrule("payload",payload),setrule("statusCode",str(status),"num")])

nodes.append({"id":TAB,"type":"tab","label":"Event sign-up (A06 low-code)","disabled":False,
  "info":"Assignment #06 low-code implementation. Same contract as code-based version. Fictional data only."})
sample=[
 {"id":"EV-01","title":"Intro to Git Workshop","capacity":3,"status":"open","registrations":[{"id":"EV-01-001","name":"Aigerim Nurlan","email":"aigerim@example.edu"}]},
 {"id":"EV-02","title":"Campus Hackathon Briefing","capacity":2,"status":"open","registrations":[{"id":"EV-02-001","name":"Daniyar Serik","email":"daniyar@example.edu"},{"id":"EV-02-002","name":"Madina Abay","email":"madina@example.edu"}]},
 {"id":"EV-03","title":"Robotics Club Demo","capacity":10,"status":"closed","registrations":[]}]
# --- data load
n("inj_load","inject",140,60,[["chg_load"]],name="On start: load sample data",props=[{"p":"payload"}],
  repeat="",crontab="",once=True,onceDelay="0.1",topic="",payload="",payloadType="date")
n("chg_load","change",420,60,[["chg_pub_dash"]],name="Set global.events (fictional)",
  rules=[{"t":"set","p":"events","pt":"global","to":json.dumps(sample,ensure_ascii=False),"tot":"json"}])
# --- public view (shared)
PUB='$globalContext("events").{"id": id, "title": title, "capacity": capacity, "status": status, "seatsLeft": capacity - $count(registrations)}'
n("http_ev","http in",130,140,[["chg_pub_http"]],name="GET /api/events",url="/api/events",method="get",upload=False,swaggerDoc="")
n("chg_pub_http","change",420,140,[["resp_ev"]],name="Public view (no e-mails)",
  rules=[setrule("payload",'{"ok": true, "events": [%s]}'%PUB)])
n("resp_ev","http response",680,140,[],name="",statusCode="",headers={})
# --- HTTP register
n("http_reg","http in",140,220,[["lc_http"]],name="POST /api/register",url="/api/register",method="post",upload=False,swaggerDoc="")
n("lc_http","link call",400,220,[["resp_reg"]],name="call Register rules",links=["lin"],linkType="static",timeout="30")
n("resp_reg","http response",640,220,[],name="",statusCode="",headers={})
# --- Dashboard
n("ui_form","ui-form",150,300,[["lc_ui"]],name="Sign-up form",group="ui_group",label="",order=1,width=0,height=0,
  options=[{"label":"Event ID (EV-01, EV-02, EV-03)","key":"eventId","type":"text","required":False,"rows":None},
           {"label":"Full name","key":"name","type":"text","required":False,"rows":None},
           {"label":"E-mail","key":"email","type":"text","required":False,"rows":None}],
  formValue={"eventId":"","name":"","email":""},payload="",submit="Register",cancel="Clear",resetOnSubmit=False,
  topic="topic",topicType="msg",splitLayout="",className="")
n("lc_ui","link call",400,300,[["chg_ui_text","chg_pub_dash"]],name="call Register rules",links=["lin"],linkType="static",timeout="30")
n("chg_ui_text","change",660,300,[["ui_text"]],name="Format message",
  rules=[setrule("payload",'payload.message & (payload.ok ? " Registration ID: " & payload.registrationId & ". Seats left: " & $string(payload.seatsLeft) & "." : "")')])
n("ui_text","ui-text",900,300,[],name="Result",group="ui_group",order=2,width=0,height=0,label="Result:",format="{{msg.payload}}",
  layout="col-center",style=False,font="",fontSize=16,color="#717171",wrapText=True,className="")
n("chg_pub_dash","change",660,360,[["ui_table"]],name="Public view for table",rules=[setrule("payload","[%s]"%PUB)])
n("ui_table","ui-table",900,360,[],name="Events",group="ui_group",label="Events",order=3,width=0,height=0,maxrows=0,
  passthru=False,autocols=True,showSearch=False,deselect=True,selectionType="none",columns=[],mobileBreakpoint="sm",
  mobileBreakpointType="defaults",action="replace",className="")
# --- Register rules
n("lin","link in",120,460,[["chg_norm"]],name="Register rules",links=[])
NORM='''(
  $p := payload;
  $obj := $type($p) = "object";
  $ok := $obj and $type($p.eventId) = "string" and $type($p.name) = "string" and $type($p.email) = "string";
  {
    "valid": $ok,
    "eventId": $ok ? $uppercase($trim($p.eventId)) : "",
    "name": $ok ? $trim($p.name) : "",
    "email": $ok ? $lowercase($trim($p.email)) : ""
  }
)'''
n("chg_norm","change",320,460,[["sw_valid"]],name="Normalize input (trim, case)",rules=[setrule("input",NORM)])
NAME_RE="/^%s[%s '.-]*$/"%(L,L[1:-1].join("") if False else L, ) if False else None
name_re="/^"+L+"(?:["+L[1:-1]+" '.-]*["+L[1:-1]+".])?$/"
n("sw_valid","switch",540,460,[["f_input"],["f_evid"],["f_name"],["f_email"],["chg_lookup"]],name="Validate input",
  property="input",propertyType="msg",checkall="false",outputs=5,repair=False,
  rules=[{"t":"jsonata_exp","v":"$not(input.valid)","vt":"jsonata"},
         {"t":"jsonata_exp","v":"$not($contains(input.eventId, /^EV-[0-9]{2}$/))","vt":"jsonata"},
         {"t":"jsonata_exp","v":"$length(input.name) < 2 or $length(input.name) > 50 or $not($contains(input.name, %s))"%name_re,"vt":"jsonata"},
         {"t":"jsonata_exp","v":"$length(input.email) > 100 or $not($contains(input.email, /^[^\\s@]+@[A-Za-z0-9-]+(?:\\.[A-Za-z0-9-]+)+$/))","vt":"jsonata"},
         {"t":"else"}])
fail_node("f_input",400,"INVALID_INPUT",400,'"Fields eventId, name and email are required and must be text."')
fail_node("f_evid",440,"INVALID_INPUT",400,'"Event ID must look like EV-01."')
fail_node("f_name",480,"INVALID_NAME",400,'"Name must be 2-50 characters and contain only letters, spaces, hyphens, apostrophes or dots."')
fail_node("f_email",520,"INVALID_EMAIL",400,'"Please enter a valid e-mail address, for example name@example.edu."')
DECIDE='''(
  $e := event;
  $not($exists($e)) ? "EVENT_NOT_FOUND" :
  $e.status != "open" ? "EVENT_CLOSED" :
  (input.email in $e.registrations.email) ? "ALREADY_REGISTERED" :
  $count($e.registrations) >= $e.capacity ? "EVENT_FULL" : "REGISTERED"
)'''
SAVE='outcome = "REGISTERED" ? ($globalContext("events") ~> | $[id = $$.input.eventId] | {"registrations": $append(registrations, {"id": $$.registrationId, "name": $$.input.name, "email": $$.input.email})} |) : $globalContext("events")'
# Fix LC-1 (race): read, decide and write happen in ONE change node, so no other message can run between check and save.
n("chg_lookup","change",560,600,[["sw_rules"]],name="Decide + save atomically",rules=[
  setrule("event",'$globalContext("events")[id = $$.input.eventId]'),
  setrule("outcome",DECIDE),
  setrule("registrationId",'outcome = "REGISTERED" ? input.eventId & "-" & $pad($string($count(event.registrations) + 1), -3, "0") : ""'),
  {"t":"set","p":"events","pt":"global","to":SAVE,"tot":"jsonata"}])
n("sw_rules","switch",780,600,[["f_nf"],["f_closed"],["f_dup"],["f_full"],["chg_save"]],name="Route by outcome",
  property="outcome",propertyType="msg",checkall="false",outputs=5,repair=False,
  rules=[{"t":"eq","v":c,"vt":"str"} for c in ["EVENT_NOT_FOUND","EVENT_CLOSED","ALREADY_REGISTERED","EVENT_FULL","REGISTERED"]])
fail_node("f_nf",580,"EVENT_NOT_FOUND",404,'"Event " & input.eventId & " does not exist."')
fail_node("f_closed",620,"EVENT_CLOSED",409,'"Registration for this event is closed."')
fail_node("f_dup",660,"ALREADY_REGISTERED",409,'"This e-mail is already registered for this event."',', "seatsLeft": event.capacity - $count(event.registrations)')
fail_node("f_full",700,"EVENT_FULL",409,'"Sorry, this event is full."',', "seatsLeft": 0')
n("chg_save","change",1050,760,[["lout"]],name="Success response",rules=[
  setrule("payload",'{"ok": true, "code": "REGISTERED", "message": "Registered for " & event.title & ".", "registrationId": registrationId, "seatsLeft": event.capacity - $count(event.registrations) - 1}'),
  setrule("statusCode","201","num")])
n("lout","link out",1300,620,None,name="return",mode="return",links=[])
# dashboard config nodes (global)
nodes += [
 {"id":"ui_base","type":"ui-base","name":"A06 Dashboard","path":"/dashboard","appIcon":"","includeClientData":True,
  "acceptsClientConfig":["ui-notification","ui-control"],"showPathInSidebar":False,"showPageTitle":True,"navigationStyle":"none","titleBarStyle":"default"},
 {"id":"ui_theme","type":"ui-theme","name":"Default","colors":{"surface":"#2457c5","primary":"#2457c5","bgPage":"#f4f6f8","groupBg":"#ffffff","groupOutline":"#cccccc"},
  "sizes":{"density":"default","pagePadding":"12px","groupGap":"12px","groupBorderRadius":"4px","widgetGap":"12px"}},
 {"id":"ui_page","type":"ui-page","name":"Event sign-up","ui":"ui_base","path":"/signup","icon":"home","layout":"grid","theme":"ui_theme","order":1,"className":"","visible":"true","disabled":"false"},
 {"id":"ui_group","type":"ui-group","name":"Student Event Organizer (low-code)","page":"ui_page","width":"6","height":"1","order":1,"showTitle":True,"className":"","visible":"true","disabled":"false","groupType":"default"}]
json.dump(nodes,open(sys.argv[1],"w"),indent=2,ensure_ascii=False)
print(len(nodes),"nodes")
