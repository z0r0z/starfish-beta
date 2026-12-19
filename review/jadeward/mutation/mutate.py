#!/usr/bin/env python3
"""Hand-written mutants at the enforcement sites of TacitBlocksV2 (docs/INVARIANTS.md), run against the shipped suites.
A mutant is one line of src/TacitBlocksV2.sol with a check removed or weakened. Killed = a test fails that passes on the
neutral mutant M00 (a change of bytecode with no change of rule), in `forge test` or in the fv/adversarial profile."""
import json, os, re, subprocess, sys, time, shutil
ROOT=os.getcwd(); SRC=ROOT+"/src/TacitBlocksV2.sol"   # run from contracts/starfish
ORIG=open(SRC).read().split("\n")
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"results.run.json")
# (id, invariant, line, old, new, what)
M=[
("M00","-",163,"PUSH_GAS = 10_000","PUSH_GAS = 10_001","neutral: bytecode changes, no rule changes"),
("M01","limit4/V3",796," || held + amount > _capIn(caps, asset)","","deposit ignores the cap"),
("M02","V4",805,"if (SafeTransferLib.balanceOf(token, address(this)) - before != base) revert BadValue();","","deposit does not check what arrived"),
("M03","G7",828,"if (p.forced > queueDone) revert DepositQueued();","","reclaim of a deposit a queued entry names"),
("M04","G2",1065,"if (lead != address(0) && msg.sender != lead) revert NotYourTurn();","","anyone lands inside the leader window"),
("M05","A8",1076,"if (disabled & (1 << i) != 0) continue;","if (disabled & (1 << i) != 0 || i == 1) continue;","verifier 1 is never asked"),
("M06","A3",1081,"if (_listHash(2, nSpends, abi.encodePacked(lists.nullifiers)) != w[5]) revert BadList(2);","","nullifier list unchecked"),
("M07","A3",1084,"if (!knownRoot[lists.anchors[i]]) revert UnknownAnchor(lists.anchors[i]);","","anchors need not be known roots"),
("M08","D2",1098,"_listHash(4, nDeposits, deposits) != w[7] || ","","deposit list unchecked against the words"),
("M09","D2",1108,"if (pending[key].refund == address(0)) revert NoSuchDeposit(i);","","a block takes in a deposit nobody made"),
("M10","D2",1109,"delete pending[key];","","a deposit taken in stays pending"),
("M11","V3",1118,"if (taken > amount) revert Insolvent();","","a deposit may cost more than was paid"),
("M12","V3",1124,"if (held > _capIn(capsThen, asset)) revert OverCap();","","take-in ignores the cap"),
("M13","A3",1130,"if (_listHash(5, nExits, exits) != w[8]) revert BadList(5);","","exit list unchecked against the words"),
("M14","V3",1148,"if (uint64(v >> 64) != inChain_[a]) revert Insolvent();","","stated pools need not be the contract count"),
("M15","D3",1240,"if (w[0] != state || w[2] != noteRoot) revert NotOnTop();","if (w[2] != noteRoot) revert NotOnTop();","block need not start from the current state"),
("M16","G1",1244," || t < lastTime","","block time may go backwards"),
("M17","A2",1247,"if (w[9] != SPEND_VK) revert WrongRelation();","","any spend relation"),
("M18","G1",1249," || w[11] != queueHash[done]","","queue hash unchecked"),
("M19","G3",1257,"skip > done - queueDone || t < uint256(lastLanded) + wait || t < queuedAt(queueDone) + FORCE_DELAY + wait","skip > done - queueDone","pass-over without the chain being stuck"),
("M20","limit",1263,"if (w[17] != capsThen) revert WrongCaps();","","caps word unchecked"),
("M21","G1",1270,"&& done - queueDone - skip < MAX_FORCED","&& done - queueDone - skip < 1","one overdue entry per block is enough"),
("M22","G2",1272,"if (backlog && done == queueDone) revert QueueOverdue();","","a backlog landing may read nothing"),
("M23","V5",1314,"owed[asset][to] = 0;","","withdraw does not clear the credit"),
("M24","V5",1312,"if (_deadEnd(to)) revert BadAddress(0);","","withdraw to a dead end"),
("M25","G5",1361,"if (!_exodusDue(i)) revert NotStuck();","","anyone freezes at any time"),
("M26","G6",1362,"if (s.length != STATE_LEN || sha256(abi.encodePacked(STATE_DOMAIN, s)) != state) revert BadState();","if (s.length != STATE_LEN) revert BadState();","freeze on any state bytes"),
("M27","A4",1436,"if (t == 0 || block.timestamp < t + REVEAL_DELAY) revert TooSoon();","if (t == 0) revert TooSoon();","bind without the reveal delay"),
("M28","A4",1439,"if (b.to != address(0) && t >= b.committedAt) revert AlreadyBound();","","a later commitment takes a binding"),
("M29","A4",1455,"to == address(0) || block.timestamp < uint256(b.boundAt) + BIND_SETTLE","to == address(0)","exit without the settle period"),
("M30","D4",1481,"exited[nf] = true;","","a note exits twice"),
("M31","D4",1478,"n.lowIndex >= exodusNfSize || n.lowValue >= nf || ","n.lowIndex >= exodusNfSize || ","spent-note witness: low value unchecked"),
("M32","V7",1487,"if (units > uint256(p.pool) - exodusTaken[asset]) revert Insolvent();","","exodus exits past the pool"),
("M33","V5",1020,"i < queueDone || i >= queued || fee == 0","i >= queued || fee == 0","refund of a fee a block already paid"),
("M34","V5",1021,"forcedAt[i] = v & ~(FEE_MASK << 40);","","a forced fee is refunded twice"),
("M35","A9",656,"if (i == 0 && !stuck()) revert NotStuck();","","verifier 0 dropped from a live chain"),
("M36","A9",652,"if (d == 0 || block.timestamp < dropAt) revert TooSoon();","if (d == 0) revert TooSoon();","drop without the notice period"),
("M37","V6",747,"if (pendingIn[TAC_ASSET] != 0) revert PendingTac();","","TAC switched with deposits pending"),
("M38","A10",745,"if (tacToken == SWITCHED_TAC) revert Switched();","","TAC switched twice"),
("M39","G7",959,"if (p.refund != msg.sender) revert NotDepositor();","if (p.refund == address(0)) revert NotDepositor();","anyone ties a queued entry to a deposit"),
("M40","G7",960,"if (p.forced > queueDone) revert DepositQueued();","","a deposit named by two queued entries"),
("M41","limit",964,"msg.value < forceFeeNow() || ","","forced entries posted for free"),
("M42","A2",1136,"if (to >> 160 != 0 || to == 0) revert BadAddress(i);","","exit to a malformed address"),
("M43","G8",1217,"if (!_deadEnd(to)) {","if (true) {","payout pushed to a dead end"),
("M44","V7",1376,"pendingIn[asset] * UNIT + totalOwed[asset]","totalOwed[asset]","freeze sets pending deposits aside for exits"),
("M45","V5",1169,"uint256 i = queueDone + skip; i < done","uint256 i = queueDone; i < done","a block is paid the fee of entries it passed over"),
("M46","G7",787,"if (refund == address(0) || _deadEnd(refund)) revert BadAddress(0);","if (refund == address(0)) revert BadAddress(0);","deposit refundable to a dead end"),
("M47","A2",1246,"if (feeTo != address(0) && _deadEnd(feeTo)) revert BadFeeTo();","","fees named to a dead end"),
("M48","A10",502,"if (msg.sender != GOVERNANCE || GOVERNANCE == address(0)) revert NotGovernance();","","anyone is governance"),
("M49","R3",493,"if (locked) revert Reentered();","","no reentrancy lock"),
("M50","V3",1300,"if (out > held[uint256(asset) - 1]) revert Insolvent();","if (false) revert Insolvent();","moves may pass the pool (underflow aside)"),
("M51","G9",786,"if (successor != address(0)) revert Retired_();","","deposits after retirement"),
("M52","V7",1489,"units * exodusHeld[asset] / p.pool","units * UNIT","exodus pays face value whatever was set aside"),
("M53","G4",1396,"if (block.timestamp < late + EXODUS_AFTER) return false;","","freeze before the 30 days"),
("M54","A9",627,"if (_enabledCount() < 2) revert BadVerifierSet();","","a drop of the last verifier can be scheduled"),
("M55","A9",655,"if (_enabledCount() < 2) revert BadVerifierSet();","","the last verifier can be dropped"),
]
def fails(env=None):
    e=dict(os.environ); e.update(env or {})
    p=subprocess.run(["forge","test"],cwd=ROOT,env=e,capture_output=True,text=True)
    out=p.stdout+p.stderr
    if "Compiler run failed" in out or "Error (" in out and "Compiling" in out and "Ran " not in out: return None,out[-600:]
    return set(re.findall(r"\[FAIL[^\]]*\]\s+(\w+)\(",out)),""
only=sys.argv[1:]
res=json.load(open(OUT)) if os.path.exists(OUT) else {}
for mid,inv,line,old,new,what in M:
    if only and mid not in only: continue
    if mid in res and not only: continue
    L=list(ORIG)
    if old not in L[line-1]:
        res[mid]={"error":"pattern not on line %d: %s"%(line,L[line-1].strip()[:90])}; print(mid,res[mid]); continue
    L[line-1]=L[line-1].replace(old,new,1)
    open(SRC,"w").write("\n".join(L))
    t=time.time(); a,err=fails(); b,err2=(set(),"") if a is None else fails({"FOUNDRY_TEST":"fv/adversarial"})
    res[mid]={"inv":inv,"line":line,"what":what,"secs":int(time.time()-t)}
    if a is None or b is None: res[mid]["error"]="build: "+(err or err2)[-300:]
    else: res[mid]["main"]=sorted(a); res[mid]["adv"]=sorted(b)
    print(mid,res[mid].get("error") or (len(a),len(b)),res[mid]["secs"],flush=True)
    json.dump(res,open(OUT,"w"),indent=1)
open(SRC,"w").write("\n".join(ORIG))
