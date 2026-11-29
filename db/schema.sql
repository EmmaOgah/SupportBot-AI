CREATE DATABASE IF NOT EXISTS supportbot_ai
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE supportbot_ai;

CREATE TABLE IF NOT EXISTS users (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(120) NOT NULL,
    email           VARCHAR(190) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role            ENUM('customer','admin') NOT NULL DEFAULT 'customer',
    is_active       TINYINT(1) NOT NULL DEFAULT 1,
    failed_attempts INT NOT NULL DEFAULT 0,
    locked_until    DATETIME NULL,
    last_login      DATETIME NULL,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS faqs (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    category    VARCHAR(80)  NOT NULL,
    question    VARCHAR(500) NOT NULL,
    answer      TEXT         NOT NULL,
    is_active   TINYINT(1)   NOT NULL DEFAULT 1,
    created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
                ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_faq_category (category)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS faq_patterns (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    faq_id   INT NOT NULL,
    pattern  VARCHAR(500) NOT NULL,
    CONSTRAINT fk_pattern_faq FOREIGN KEY (faq_id)
        REFERENCES faqs(id) ON DELETE CASCADE,
    INDEX idx_pattern_faq (faq_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS conversations (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    user_id       INT NOT NULL,
    status        ENUM('open','escalated','closed') NOT NULL DEFAULT 'open',
    message_count INT NOT NULL DEFAULT 0,
    started_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ended_at      DATETIME NULL,
    CONSTRAINT fk_conv_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_conv_user (user_id),
    INDEX idx_conv_status (status)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS messages (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    conversation_id INT NOT NULL,
    sender          ENUM('user','bot','agent') NOT NULL,
    content         TEXT NOT NULL,
    matched_faq_id  INT NULL,
    intent_category VARCHAR(80) NULL,
    confidence      DECIMAL(5,4) NULL,
    is_fallback     TINYINT(1) NOT NULL DEFAULT 0,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_msg_conv FOREIGN KEY (conversation_id)
        REFERENCES conversations(id) ON DELETE CASCADE,
    CONSTRAINT fk_msg_faq FOREIGN KEY (matched_faq_id)
        REFERENCES faqs(id) ON DELETE SET NULL,
    INDEX idx_msg_conv (conversation_id),
    INDEX idx_msg_fallback (is_fallback)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS orders (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    order_code       VARCHAR(40) NOT NULL UNIQUE,
    customer_email   VARCHAR(190) NOT NULL,
    customer_name    VARCHAR(120) NOT NULL,
    status           ENUM('processing','shipped','out_for_delivery',
                          'delivered','cancelled') NOT NULL DEFAULT 'processing',
    items_summary    VARCHAR(500) NOT NULL,
    total_amount     DECIMAL(10,2) NOT NULL,
    placed_at        DATETIME NOT NULL,
    expected_delivery DATE NULL,
    updated_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                     ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_order_email (customer_email),
    INDEX idx_order_status (status)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS escalations (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    conversation_id INT NOT NULL,
    user_id         INT NOT NULL,
    query_text      TEXT NOT NULL,
    reason          VARCHAR(255) NOT NULL,
    status          ENUM('open','in_progress','resolved') NOT NULL DEFAULT 'open',
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at     DATETIME NULL,
    CONSTRAINT fk_esc_conv FOREIGN KEY (conversation_id)
        REFERENCES conversations(id) ON DELETE CASCADE,
    CONSTRAINT fk_esc_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_esc_status (status)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS evaluation_samples (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    query_text       VARCHAR(500) NOT NULL,
    expected_faq_id  INT NOT NULL,
    created_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_eval_faq FOREIGN KEY (expected_faq_id)
        REFERENCES faqs(id) ON DELETE CASCADE
) ENGINE=InnoDB;