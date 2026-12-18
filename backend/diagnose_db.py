from db import ready,error_code,DB
if __name__=='__main__':
    try:
        if not DB: raise ValueError('Cloud database not configured')
        ready(); print('DB_READY: connection and tables verified')
    except Exception as exc:
        print(error_code(exc)); raise SystemExit(1) from None
