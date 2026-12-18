"""Postgres session advisory locks prevent duplicate processing; crash releases lock.
Queue persists until job reaches review or failure. Each pass commits one episode.
"""
import time,os
from app import worker
from db import conn,sql,run,DB,ready,error_code
if not DB:raise RuntimeError('Worker requires PostgreSQL')
def tick():
 for row in run('SELECT job FROM queue ORDER BY created LIMIT 100',fetch=True):
  j=row['job']
  with conn() as c:
   if not sql(c,'SELECT pg_try_advisory_lock(hashtextextended(?,0)) AS locked',(j,)).fetchone()['locked']:continue
   try:
    current=run('SELECT status FROM jobs WHERE id=?',(j,),True)
    if current and current[0]['status']=='running':worker(j)
    with conn() as tx:
     sql(tx,"DELETE FROM queue WHERE job=? AND NOT EXISTS (SELECT 1 FROM jobs WHERE id=? AND status='running')",(j,j))
     sql(tx,'UPDATE queue SET created=? WHERE job=?',(time.time(),j))
   finally:sql(c,'SELECT pg_advisory_unlock(hashtextextended(?,0))',(j,))
   return True
 return False
if __name__=='__main__':
 while True:
  try:
   ready()
   if not tick():time.sleep(2)
  except Exception as e:
   print('worker error',error_code(e),flush=True);time.sleep(5)
