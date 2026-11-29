GRANT ALL PRIVILEGES ON geprek_tps.* TO 'geprek_tps'@'%';
GRANT ALL PRIVILEGES ON geprek_oas.* TO 'geprek_oas'@'%';
GRANT ALL PRIVILEGES ON geprek_kms.* TO 'geprek_kms'@'%';
GRANT ALL PRIVILEGES ON geprek_mis.* TO 'geprek_mis'@'%';
GRANT ALL PRIVILEGES ON geprek_dss.* TO 'geprek_dss'@'%';
GRANT ALL PRIVILEGES ON geprek_es.* TO 'geprek_es'@'%';
GRANT ALL PRIVILEGES ON geprek_eis.* TO 'geprek_eis'@'%';
GRANT SELECT ON geprek_tps.* TO 'geprek_reader'@'%';
FLUSH PRIVILEGES;
