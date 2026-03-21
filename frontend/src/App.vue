<template>
  <div class="app">
    <div class="wrapper">
      <div class="badge">GENLAYER NETWORK — LIVE VOTE</div>
      <h1>Should <span>GenLayer</span> be the future of AI blockchain?</h1>
      <p class="desc">Cast your vote on-chain. AI validators verify each submission through consensus before it's recorded permanently.</p>

      <div class="card">
        <div class="card-label">Cast your vote</div>
        <div v-if="status" :class="['status', statusType]">{{ status }}</div>
        <textarea v-model="reason" rows="2" placeholder="Share your reason for voting..."></textarea>
        <div class="vote-btns">
          <button class="btn btn-yes" @click="castVote('yes')">Vote Yes</button>
          <button class="btn btn-no" @click="castVote('no')">Vote No</button>
        </div>
      </div>

      <div class="card">
        <div class="card-label">Live results</div>
        <div class="metrics">
          <div class="metric">
            <div class="metric-val yes">{{ results.yes_votes }}</div>
            <div class="metric-lbl">YES VOTES</div>
          </div>
          <div class="metric">
            <div class="metric-val no">{{ results.no_votes }}</div>
            <div class="metric-lbl">NO VOTES</div>
          </div>
          <div class="metric">
            <div class="metric-val total">{{ results.total_voters }}</div>
            <div class="metric-lbl">TOTAL</div>
          </div>
        </div>
        <div class="bars">
          <div class="bar-row">
            <span class="bar-lbl yes">YES</span>
            <div class="bar-track"><div class="bar-fill yes" :style="{ width: yesPct + '%' }"></div></div>
            <span class="bar-pct">{{ yesPct }}%</span>
          </div>
          <div class="bar-row">
            <span class="bar-lbl no">NO</span>
            <div class="bar-track"><div class="bar-fill no" :style="{ width: noPct + '%' }"></div></div>
            <span class="bar-pct">{{ noPct }}%</span>
          </div>
        </div>
        <div :class="['winner', winnerClass]">{{ results.current_winner }}</div>
        <button class="refresh-btn" @click.prevent="fetchResults">REFRESH RESULTS</button>
      </div>

      <div class="footer">
        <p class="contract-addr">Contract: {{ contractAddress }}</p>
        <p class="powered">Built by Jonze100 | Powered by GenLayer — AI-native blockchain</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'

const contractAddress = import.meta.env.VITE_CONTRACT_ADDRESS
const RPC = 'https://studio.genlayer.com/api'

const reason = ref('')
const status = ref('')
const statusType = ref('')
const results = ref({ yes_votes: 0, no_votes: 0, total_voters: 0, current_winner: 'Voting still open' })

const yesPct = computed(() => results.value.total_voters > 0 ? Math.round((results.value.yes_votes / results.value.total_voters) * 100) : 0)
const noPct = computed(() => results.value.total_voters > 0 ? Math.round((results.value.no_votes / results.value.total_voters) * 100) : 0)
const winnerClass = computed(() => {
  const w = results.value.current_winner
  if (w.includes('YES')) return 'winner yes'
  if (w.includes('NO')) return 'winner no'
  if (w.includes('tie')) return 'winner tie'
  return 'winner open'
})

async function castVote(choice: string) {
  if (!reason.value.trim()) { status.value = 'Please enter a reason before voting.'; statusType.value = 'error'; return }
  status.value = 'Submitting your vote to the GenLayer network...'; statusType.value = 'loading'
  try {
    await fetch(RPC, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'eth_sendTransaction', params: [{ to: contractAddress, data: JSON.stringify({ method: 'vote', args: [choice, reason.value] }) }] })
    })
    status.value = `Vote "${choice}" submitted! AI validators are processing your vote.`; statusType.value = 'success'
    reason.value = ''
    setTimeout(fetchResults, 4000)
  } catch(e) {
    status.value = 'Cannot connect to GenLayer. Make sure it is running.'; statusType.value = 'error'
  }
}

async function fetchResults() {
  try {
    const res = await fetch(RPC, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ jsonrpc: '2.0', id: 2, method: 'eth_call', params: [{ to: contractAddress, data: JSON.stringify({ method: 'get_results', args: [] }) }] })
    })
    const data = await res.json()
    if (data.result) results.value = typeof data.result === 'string' ? JSON.parse(data.result) : data.result
  } catch(e) { console.log('GenLayer not reachable') }
}

onMounted(() => { fetchResults(); setInterval(fetchResults, 10000) })
</script>

<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
:root { --yes: #00E5A0; --no: #FF4D6D; --bg: #0A0A0F; --surface: #111118; --surface2: #1A1A24; --border: rgba(255,255,255,0.08); --text: #F0EEF8; --muted: rgba(240,238,248,0.45); --accent: #7B6FFF; }
body { font-family: 'Syne', sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; }
.app { display: flex; justify-content: center; padding: 3rem 1rem; }
.wrapper { width: 100%; max-width: 560px; }
.badge { display: inline-flex; align-items: center; gap: 6px; font-size: 11px; color: var(--accent); border: 1px solid rgba(123,111,255,0.3); border-radius: 100px; padding: 4px 12px; margin-bottom: 2rem; letter-spacing: 0.08em; }
h1 { font-size: clamp(28px, 6vw, 42px); font-weight: 800; line-height: 1.1; letter-spacing: -0.02em; margin-bottom: 1rem; }
h1 span { color: var(--accent); }
.desc { font-size: 15px; color: var(--muted); line-height: 1.6; margin-bottom: 2.5rem; }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: 20px; padding: 1.75rem; margin-bottom: 1rem; }
.card-label { font-size: 10px; letter-spacing: 0.12em; color: var(--muted); text-transform: uppercase; margin-bottom: 1rem; }
textarea { width: 100%; background: var(--surface2); border: 1px solid var(--border); border-radius: 12px; padding: 12px 14px; font-size: 14px; color: var(--text); resize: none; outline: none; margin-bottom: 1rem; line-height: 1.5; }
.vote-btns { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.btn { padding: 14px; border-radius: 12px; font-size: 15px; font-weight: 700; cursor: pointer; border: 1px solid transparent; transition: all 0.15s; }
.btn-yes { background: rgba(0,229,160,0.1); border-color: rgba(0,229,160,0.3); color: var(--yes); }
.btn-no { background: rgba(255,77,109,0.1); border-color: rgba(255,77,109,0.3); color: var(--no); }
.status { font-size: 13px; padding: 10px 14px; border-radius: 10px; margin-bottom: 1rem; }
.status.success { background: rgba(0,229,160,0.1); color: var(--yes); }
.status.error { background: rgba(255,77,109,0.1); color: var(--no); }
.status.loading { background: rgba(123,111,255,0.1); color: var(--accent); }
.metrics { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin-bottom: 1.5rem; }
.metric { background: var(--surface2); border-radius: 12px; padding: 14px 12px; text-align: center; }
.metric-val { font-size: 26px; font-weight: 800; margin-bottom: 2px; }
.metric-val.yes { color: var(--yes); } .metric-val.no { color: var(--no); } .metric-val.total { color: var(--accent); }
.metric-lbl { font-size: 10px; color: var(--muted); letter-spacing: 0.06em; }
.bars { margin-bottom: 1.5rem; }
.bar-row { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.bar-lbl { font-size: 12px; width: 22px; font-weight: 500; }
.bar-lbl.yes { color: var(--yes); } .bar-lbl.no { color: var(--no); }
.bar-track { flex: 1; height: 8px; background: var(--surface2); border-radius: 4px; overflow: hidden; }
.bar-fill { height: 100%; border-radius: 4px; transition: width 0.5s ease; }
.bar-fill.yes { background: var(--yes); } .bar-fill.no { background: var(--no); }
.bar-pct { font-size: 12px; color: var(--muted); width: 32px; text-align: right; }
.winner { display: inline-flex; padding: 8px 16px; border-radius: 100px; font-size: 13px; font-weight: 700; }
.winner.yes { background: rgba(0,229,160,0.1); color: var(--yes); }
.winner.no { background: rgba(255,77,109,0.1); color: var(--no); }
.winner.open { background: var(--surface2); color: var(--muted); }
.refresh-btn { width: 100%; margin-top: 1.25rem; padding: 11px; background: transparent; border: 1px solid var(--border); border-radius: 10px; color: var(--muted); font-size: 12px; cursor: pointer; letter-spacing: 0.06em; }
.footer { margin-top: 2rem; text-align: center; }
.contract-addr { font-size: 10px; color: rgba(255,255,255,0.2); word-break: break-all; }
.powered { font-size: 11px; color: rgba(255,255,255,0.2); margin-top: 6px; }
</style>
