package dcrms.common;

import java.io.Serializable;

/**
 * Serializable outcome wrapper returned after submitting or cancelling a reservation.
 */
public class ReservationResponse implements Serializable {
    private static final long serialVersionUID = 1L;

    private final boolean success;
    private final String message;
    private final ReservationRecord record;

    public ReservationResponse(boolean success, String message, ReservationRecord record) {
        this.success = success;
        this.message = message;
        this.record = record;
    }

    public boolean isSuccess() {
        return success;
    }

    public String getMessage() {
        return message;
    }

    public ReservationRecord getRecord() {
        return record;
    }

    @Override
    public String toString() {
        return String.format("ReservationResponse{success=%s, message='%s', record=%s}",
                success, message, record);
    }
}
