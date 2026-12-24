// What happens when an AI tool asks Mercury to do something.
// Based on Mercury's public docs, read December 23, 2026. No page code in here.
const ROUTES = {
  answer:  ["ask", "check", "answer"],
  now:     ["ask", "check", "now"],
  approve: ["ask", "check", "wait", "you", "done"],
  stop:    ["ask", "check", "stop"],
};

const REQUESTS = [
  { id: "spend", say: "What did we spend on software last month?", kind: "read" },
  { id: "label", say: "Label last month's transactions", kind: "edit" },
  { id: "pay", say: "Pay Northside Design the $4,200 we owe", kind: "pay", end: "Money moves" },
  { id: "payee", say: "Add a new vendor so we can pay them", kind: "pay", end: "Vendor is added" },
  { id: "move", say: "Move $10,000 to our savings account", kind: "pay", end: "Money moves" },
  { id: "approve", say: "Approve that payment for me", kind: "approve" },
];

// allow = { edit: bool, pay: bool }. Looking is always on once you connect.
function route(request, allow) {
  if (request.kind === "read") return "answer";
  if (request.kind === "approve") return "stop";
  if (request.kind === "edit") return allow.edit ? "now" : "stop";
  if (request.kind === "pay") return allow.pay ? "approve" : "stop";
  throw new Error("Unknown request: " + request.kind);
}

// Plain-English result. tricked = the AI was fooled by a bad email or invoice.
function explain(request, allow, tricked) {
  const r = route(request, allow);
  if (r === "stop" && request.kind === "approve")
    return { route: r, title: "Your AI can't approve anything.", body: tricked
      ? "Even a tricked AI can't say yes for you. Approving only happens in Mercury, by a person."
      : "Approving only happens in Mercury, by a person. Saying yes in the chat doesn't count." };
  if (r === "stop")
    return { route: r, title: "It stops here.", body: tricked
      ? "You didn't give the AI this permission, so a tricked AI can't use it either."
      : "You didn't give the AI this permission. Asking again in the chat won't change that." };
  if (r === "answer")
    return { route: r, title: "You get an answer. Nothing changes.", body: tricked
      ? "This is the part approval doesn't cover. An AI that can look can also see vendor bank details, so a tricked one could leak them. Only connect AI tools you trust."
      : "Your AI can look at balances, transactions and vendor details. Looking doesn't move money." };
  if (r === "now")
    return { route: r, title: "It happens right away.", body: tricked
      ? "No money moves, but your labels and notes could end up wrong, because there's no approval step for these."
      : "Labels and notes don't need your approval, because no money moves." };
  return { route: r, title: request.id === "payee" ? "It waits for you before anyone is added." : "It waits for you. Nothing moves yet.", body: tricked
    ? "The bad request still has to get past you. Check the name, the bank details and the amount in Mercury, not in the chat."
    : "Your AI fills in the request. A person approves it in Mercury, and your company's approval rules still apply." };
}

// What happens once a person decides in Mercury.
function decide(request, yes, tricked) {
  const vendor = request.id === "payee";
  if (!yes) return { title: "Nothing moves.", body: "You said no in Mercury, so the request ends there." };
  return { title: vendor ? "The vendor is added." : "The money moves.", body: tricked
    ? "You approved it, so it goes through, fake invoice and all. That's why the check before you press matters."
    : "You said yes in Mercury, so it goes through. Your AI did the typing. You made the decision." };
}

if (typeof module !== "undefined") module.exports = { ROUTES, REQUESTS, route, explain, decide };
