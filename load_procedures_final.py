#!/usr/bin/env python3
"""
Load SQL procedures for Loan Management System
"""

import mysql.connector
from config import get_db_config

def load_procedures():
    """Load SQL procedures"""
    db_config = get_db_config()
    
    try:
        connection = mysql.connector.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password'],
            database=db_config['database'],
            auth_plugin=db_config['auth_plugin']
        )
        
        cursor = connection.cursor()
        
        # Drop existing procedures
        cursor.execute("DROP PROCEDURE IF EXISTS sp_approve_loan")
        cursor.execute("DROP PROCEDURE IF EXISTS sp_make_repayment")
        
        # Create sp_approve_loan procedure
        cursor.execute("""
        CREATE PROCEDURE sp_approve_loan(IN p_loan_id INT)
        BEGIN
          DECLARE v_amount DECIMAL(15,2);
          DECLARE v_term INT;
          DECLARE v_rate DECIMAL(7,4);
          DECLARE v_i INT DEFAULT 1;
          DECLARE v_installment DECIMAL(15,2);
          DECLARE v_due DATE;

          UPDATE loans SET status='APPROVED', updated_at=NOW() WHERE id=p_loan_id AND status='PENDING';

          SELECT amount, term_months, interest_rate INTO v_amount, v_term, v_rate FROM loans WHERE id=p_loan_id;

          SET v_installment = ROUND((v_amount + (v_amount * v_rate/100.0 * v_term)) / v_term, 2);

          SET v_due = DATE_ADD(CURRENT_DATE(), INTERVAL 30 DAY);
          WHILE v_i <= v_term DO
            INSERT INTO repayment_schedule(loan_id, installment_no, due_date, amount_due, status)
            VALUES (p_loan_id, v_i, v_due, v_installment, 'DUE');
            SET v_due = DATE_ADD(v_due, INTERVAL 1 MONTH);
            SET v_i = v_i + 1;
          END WHILE;
        END
        """)
        
        # Create sp_make_repayment procedure
        cursor.execute("""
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
        END
        """)
        
        connection.commit()
        print("✅ SQL procedures loaded successfully!")
        
    except mysql.connector.Error as err:
        print(f"❌ Database error: {err}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()
            print("🔌 Database connection closed")
    
    return True

if __name__ == "__main__":
    print("🚀 Loading SQL procedures...")
    success = load_procedures()
    if success:
        print("🎉 SQL procedures setup complete!")
    else:
        print("💥 Setup failed. Please check the error messages above.")



