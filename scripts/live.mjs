import assert from 'node:assert/strict'
import {lab} from './studionet.mjs'
const {owner,deploy,tx,read}=lab('contracts/cohort_sieve.py')
await deploy()
const rows=JSON.stringify([['north','small','web',2],['north','small','desk',3],['south','small','web',2],['south','small','desk',3]])
const allowed='Every output bucket must have at least 5 observations. Keep region. Band and channel are optional.'
const blocked='Every output bucket must have at least 6 observations. Keep region. Band and channel are optional.'
for(const [slug,policy,state] of [['published-plan',allowed,'PLANNED'],['withheld-plan',blocked,'WITHHELD']]){
  const get=()=>read('get_report',owner.address+'/'+slug)
  const prior=await tx(slug,'plan_report',[slug,rows,policy],async()=>{
    const row=await get()
    assert.equal(row.state,state)
    if(state==='PLANNED'){
      assert.deepEqual(row.dimensions,['region','band'])
      assert.deepEqual(row.groups,[[['north','small'],5],[['south','small'],5]])
    }else assert.equal(row.reason,'NO_FEASIBLE_GROUPING')
    return row
  })
  if(slug==='published-plan') await tx('duplicate-plan','plan_report',[slug,rows,blocked],async()=>{
    const row=await get()
    assert.deepEqual(row,prior)
    return row
  },{expectedError:'REPORT_ALREADY_PLANNED'})
}
