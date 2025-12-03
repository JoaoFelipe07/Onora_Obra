-- Inicialização do banco de dados Onora Obras (dados fictícios)
-- Utilize apenas para ambientes de desenvolvimento/demo

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS projects (
	id SERIAL PRIMARY KEY,
	name VARCHAR NOT NULL,
	description TEXT,
	location VARCHAR,
	start_date TIMESTAMP DEFAULT NOW(),
	end_date TIMESTAMP,
	status VARCHAR DEFAULT 'planejamento',
	budget DOUBLE PRECISION,
	road_type VARCHAR,
	total_length DOUBLE PRECISION,
	created_at TIMESTAMP DEFAULT NOW(),
	updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS equipment (
	id SERIAL PRIMARY KEY,
	name VARCHAR NOT NULL,
	type VARCHAR,
	model VARCHAR,
	status VARCHAR DEFAULT 'disponivel',
	hourly_cost DOUBLE PRECISION,
	capacity VARCHAR,
	last_maintenance TIMESTAMP,
	next_maintenance TIMESTAMP,
	created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS estimations (
	id SERIAL PRIMARY KEY,
	project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
	material_type VARCHAR,
	quantity DOUBLE PRECISION,
	unit VARCHAR,
	unit_cost DOUBLE PRECISION,
	total_cost DOUBLE PRECISION,
	ai_predicted BOOLEAN DEFAULT FALSE,
	confidence_score DOUBLE PRECISION,
	created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS equipment_allocations (
	id SERIAL PRIMARY KEY,
	project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
	equipment_id INTEGER REFERENCES equipment(id) ON DELETE CASCADE,
	start_date TIMESTAMP,
	end_date TIMESTAMP,
	hours_used DOUBLE PRECISION,
	efficiency_score DOUBLE PRECISION,
	created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS progress_reports (
	id SERIAL PRIMARY KEY,
	project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
	report_date TIMESTAMP DEFAULT NOW(),
	completion_percentage DOUBLE PRECISION,
	work_done_description TEXT,
	delays TEXT,
	weather_conditions VARCHAR,
	workforce_count INTEGER,
	created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS model_feedbacks (
	id SERIAL PRIMARY KEY,
	estimation_id INTEGER REFERENCES estimations(id) ON DELETE SET NULL,
	agent_context VARCHAR NOT NULL,
	accepted BOOLEAN DEFAULT TRUE,
	notes TEXT,
	created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users (
	id SERIAL PRIMARY KEY,
	name VARCHAR(255) NOT NULL,
	email VARCHAR(255) NOT NULL UNIQUE,
	hashed_password VARCHAR(255) NOT NULL,
	is_active BOOLEAN DEFAULT TRUE,
	is_superuser BOOLEAN DEFAULT FALSE,
	last_login_at TIMESTAMP,
	created_at TIMESTAMP DEFAULT NOW(),
	updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS refresh_tokens (
	id SERIAL PRIMARY KEY,
	token_hash VARCHAR(128) NOT NULL UNIQUE,
	user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
	user_agent VARCHAR(256),
	ip_address VARCHAR(64),
	created_at TIMESTAMP DEFAULT NOW(),
	expires_at TIMESTAMP NOT NULL,
	revoked BOOLEAN DEFAULT FALSE,
	replaced_by_token VARCHAR(128)
);

INSERT INTO projects (id, name, description, location, status, budget, road_type, total_length, created_at)
VALUES
	(1, 'Corredor Aurora - Lote Leste', 'Requalificacao modular com sensores e camada inteligente', 'Distrito Aurora, TR', 'execucao', 4100000.00, 'urbana', 6.2, NOW()),
	(2, 'Via Boreal - Segmento K7', 'Recapeamento resiliente com mistura polimera', 'Colonia Boreal, AR', 'planejamento', 2260000.00, 'rural', 18.5, NOW() - INTERVAL '20 days'),
	(3, 'Anel Solaris - Expansao Prisma', 'Ampliacao de pista com corredores autonomos', 'Cinturao Solaris, ZN', 'finalizado', 13250000.00, 'rodovia', 14.8, NOW() - INTERVAL '4 months')
ON CONFLICT (id) DO NOTHING;

SELECT setval('projects_id_seq', COALESCE((SELECT MAX(id) FROM projects), 0), true);

INSERT INTO equipment (id, name, type, model, status, hourly_cost, capacity, created_at)
VALUES
	(1, 'Escavadeira HX-320 Solstice', 'escavadeira', 'HX320-S', 'disponivel', 172.00, '1.1m3', NOW()),
	(2, 'Niveladora Boreal G4', 'motoniveladora', 'Boreal-G4', 'em_uso', 165.00, '3.5m', NOW()),
	(3, 'Compactador Orion CS5', 'rolo_compactador', 'Orion-CS5', 'disponivel', 118.00, '2.0m', NOW()),
	(4, 'Caminhao Atlas 480', 'caminhao', 'Atlas-480', 'em_uso', 98.00, '14m3', NOW()),
	(5, 'Retro Nebula 220', 'retroescavadeira', 'Nebula-220', 'manutencao', 136.00, '0.7m3', NOW())
ON CONFLICT (id) DO NOTHING;

SELECT setval('equipment_id_seq', COALESCE((SELECT MAX(id) FROM equipment), 0), true);

INSERT INTO estimations (id, project_id, material_type, quantity, unit, unit_cost, total_cost, ai_predicted, confidence_score, created_at)
VALUES
	(1, 1, 'asfalto_inteligente', 2100.00, 'm3', 468.00, 982800.00, TRUE, 0.89, NOW()),
	(2, 1, 'brita_luminosa', 4300.00, 'm3', 48.00, 206400.00, TRUE, 0.92, NOW()),
	(3, 1, 'sinalizacao_quantica', 70, 'unidade', 1340.00, 93800.00, TRUE, 0.78, NOW()),
	(4, 2, 'asfalto_inteligente', 6600.00, 'm3', 452.00, 2983200.00, TRUE, 0.85, NOW()),
	(5, 2, 'areia_tecnica', 2800.00, 'm3', 39.00, 109200.00, TRUE, 0.88, NOW())
ON CONFLICT (id) DO NOTHING;

SELECT setval('estimations_id_seq', COALESCE((SELECT MAX(id) FROM estimations), 0), true);

INSERT INTO equipment_allocations (id, project_id, equipment_id, start_date, end_date, hours_used, efficiency_score, created_at)
VALUES
	(1, 1, 1, NOW() - INTERVAL '28 days', NOW() - INTERVAL '12 days', 122.0, 0.93, NOW() - INTERVAL '28 days'),
	(2, 1, 2, NOW() - INTERVAL '21 days', NOW() - INTERVAL '6 days', 88.0, 0.87, NOW() - INTERVAL '21 days'),
	(3, 2, 3, NOW() - INTERVAL '18 days', NOW() - INTERVAL '2 days', 76.0, 0.91, NOW() - INTERVAL '18 days')
ON CONFLICT (id) DO NOTHING;

SELECT setval('equipment_allocations_id_seq', COALESCE((SELECT MAX(id) FROM equipment_allocations), 0), true);

INSERT INTO progress_reports (id, project_id, report_date, completion_percentage, work_done_description, delays, weather_conditions, workforce_count, created_at)
VALUES
	(1, 1, NOW() - INTERVAL '6 days', 62.0, 'Malha inteligente instalada no trecho L2 e calibracao dos sensores concluida.', 'Reprogramacao logistica de 2 dias', 'Ceu encoberto', 27, NOW() - INTERVAL '6 days'),
	(2, 1, NOW() - INTERVAL '14 days', 44.0, 'Base drenante concluida e prototipo de pista teste liberado.', NULL, 'Tempo firme', 29, NOW() - INTERVAL '14 days'),
	(3, 2, NOW() - INTERVAL '4 days', 18.0, 'Mobilizacao finalizada e camada de sub-base iniciada.', NULL, 'Tempo firme', 17, NOW() - INTERVAL '4 days')
ON CONFLICT (id) DO NOTHING;

SELECT setval('progress_reports_id_seq', COALESCE((SELECT MAX(id) FROM progress_reports), 0), true);

SELECT setval('users_id_seq', COALESCE((SELECT MAX(id) FROM users), 0), true);
SELECT setval('refresh_tokens_id_seq', COALESCE((SELECT MAX(id) FROM refresh_tokens), 0), true);
