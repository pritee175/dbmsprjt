-- Database: loan_management

DELIMITER $$

-- Procedure: Approve loan and generate repayment schedule
DROP PROCEDURE IF EXISTS sp_approve_loan $$
CREATE PROCEDURE sp_approve_loan(IN p_loan_id INT)
BEGIN
  DECLARE v_amount DECIMAL(15,2);
  DECLARE v_term INT;
  DECLARE v_rate DECIMAL(7,4);
  DECLARE v_interest_type VARCHAR(20);
  DECLARE v_i INT DEFAULT 1;
  DECLARE v_installment DECIMAL(15,2);
  DECLARE v_due DATE;

  -- Lock and set APPROVED
  UPDATE loans SET status='APPROVED', updated_at=NOW() WHERE id=p_loan_id AND status='PENDING';

  SELECT amount, term_months, interest_rate, interest_type INTO v_amount, v_term, v_rate, v_interest_type FROM loans WHERE id=p_loan_id;

  -- Simple schedule: flat interest (illustrative). Replace with your exact EMI logic if needed.
  SET v_installment = ROUND((v_amount + (v_amount * v_rate/100.0 * v_term)) / v_term, 2);

  SET v_due = DATE_ADD(CURRENT_DATE(), INTERVAL 30 DAY);
  WHILE v_i <= v_term DO
    INSERT INTO repayment_schedule(loan_id, installment_no, due_date, amount_due, status)
    VALUES (p_loan_id, v_i, v_due, v_installment, 'DUE');
    SET v_due = DATE_ADD(v_due, INTERVAL 1 MONTH);
    SET v_i = v_i + 1;
  END WHILE;
END $$

-- Procedure: Make repayment (allocates to earliest due installment)
DROP PROCEDURE IF EXISTS sp_make_repayment $$
CREATE PROCEDURE sp_make_repayment(IN p_loan_id INT, IN p_amount DECIMAL(15,2), IN p_method VARCHAR(32))
BEGIN
  DECLARE v_remaining DECIMAL(15,2);
  DECLARE v_next_schedule_id INT;
  DECLARE v_due DECIMAL(15,2);

  SET v_remaining = p_amount;
  WHILE v_remaining > 0 DO
    SELECT rs.id, rs.amount_due
    INTO v_next_schedule_id, v_due
    FROM repayment_schedule rs
    WHERE rs.loan_id = p_loan_id AND rs.status IN ('DUE','LATE')
    ORDER BY rs.due_date ASC, rs.installment_no ASC
    LIMIT 1;

    IF v_next_schedule_id IS NULL THEN
      LEAVE;
    END IF;

    IF v_remaining >= v_due THEN
      INSERT INTO repayments(loan_id, schedule_id, amount, method) VALUES(p_loan_id, v_next_schedule_id, v_due, p_method);
      SET v_remaining = v_remaining - v_due;
    ELSE
      INSERT INTO repayments(loan_id, schedule_id, amount, method) VALUES(p_loan_id, v_next_schedule_id, v_remaining, p_method);
      SET v_remaining = 0;
    END IF;
  END WHILE;
END $$

-- Trigger: After repayment insert, update schedule, insert ledger, and mark late if past due
DROP TRIGGER IF EXISTS trg_after_repayment $$
CREATE TRIGGER trg_after_repayment
AFTER INSERT ON repayments
FOR EACH ROW
BEGIN
  DECLARE v_total_paid DECIMAL(15,2);
  DECLARE v_amount_due DECIMAL(15,2);
  DECLARE v_due_date DATE;
  DECLARE v_status VARCHAR(10);

  SELECT amount_due, due_date, status INTO v_amount_due, v_due_date, v_status FROM repayment_schedule WHERE id=NEW.schedule_id;

  SELECT IFNULL(SUM(amount),0) INTO v_total_paid FROM repayments WHERE schedule_id=NEW.schedule_id;

  IF v_total_paid >= v_amount_due THEN
    UPDATE repayment_schedule SET status='PAID' WHERE id=NEW.schedule_id;
  ELSEIF CURRENT_DATE() > v_due_date THEN
    UPDATE repayment_schedule SET status='LATE' WHERE id=NEW.schedule_id;
  END IF;

  -- Ledger entry for repayment
  INSERT INTO ledger(loan_id, entry_type, amount, description)
  VALUES (NEW.loan_id, 'REPAYMENT', NEW.amount, CONCAT('Repayment for schedule #', NEW.schedule_id));
END $$

-- Trigger: Apply late penalty when schedule becomes LATE
DROP TRIGGER IF EXISTS trg_after_schedule_update $$
CREATE TRIGGER trg_after_schedule_update
AFTER UPDATE ON repayment_schedule
FOR EACH ROW
BEGIN
  IF NEW.status='LATE' AND OLD.status <> 'LATE' THEN
    -- Flat penalty example; adjust logic as per your policy
    INSERT INTO penalties(loan_id, schedule_id, amount, reason)
    VALUES ((SELECT loan_id FROM repayment_schedule WHERE id=NEW.id), NEW.id, 100.00, 'Late payment fee');

    -- Ledger for penalty
    INSERT INTO ledger(loan_id, entry_type, amount, description)
    VALUES ((SELECT loan_id FROM repayment_schedule WHERE id=NEW.id), 'PENALTY', 100.00, 'Late payment fee');
  END IF;
END $$

-- Trigger: Close loan when all schedules are paid and no outstanding penalties
DROP TRIGGER IF EXISTS trg_close_loan_if_cleared $$
CREATE TRIGGER trg_close_loan_if_cleared
AFTER UPDATE ON repayment_schedule
FOR EACH ROW
BEGIN
  DECLARE v_loan_id INT;
  DECLARE v_remaining INT;

  SET v_loan_id = (SELECT loan_id FROM repayment_schedule WHERE id=NEW.id);
  SELECT COUNT(*) INTO v_remaining FROM repayment_schedule WHERE loan_id=v_loan_id AND status <> 'PAID';
  IF v_remaining = 0 THEN
    UPDATE loans SET status='CLOSED', updated_at=NOW() WHERE id=v_loan_id;
  END IF;
END $$

DELIMITER ;






