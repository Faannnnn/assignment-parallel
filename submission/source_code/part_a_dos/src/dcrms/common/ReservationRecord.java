package dcrms.common;

import java.io.Serializable;

/**
 * Serializable record representing a stored campus facility reservation.
 */
public class ReservationRecord implements Serializable {
    private static final long serialVersionUID = 1L;

    private final String reservationId;
    private final String facilityId;
    private final String facilityName;
    private final String requesterId;
    private final String requesterName;
    private final String date;
    private final String timeSlot;
    private final String purpose;
    private String status;
    private final String createdAt;

    public ReservationRecord(String reservationId, String facilityId, String facilityName,
                             String requesterId, String requesterName, String date,
                             String timeSlot, String purpose, String status, String createdAt) {
        this.reservationId = reservationId;
        this.facilityId = facilityId;
        this.facilityName = facilityName;
        this.requesterId = requesterId;
        this.requesterName = requesterName;
        this.date = date;
        this.timeSlot = timeSlot;
        this.purpose = purpose;
        this.status = status;
        this.createdAt = createdAt;
    }

    public String getReservationId() {
        return reservationId;
    }

    public String getFacilityId() {
        return facilityId;
    }

    public String getFacilityName() {
        return facilityName;
    }

    public String getRequesterId() {
        return requesterId;
    }

    public String getRequesterName() {
        return requesterName;
    }

    public String getDate() {
        return date;
    }

    public String getTimeSlot() {
        return timeSlot;
    }

    public String getPurpose() {
        return purpose;
    }

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }

    public String getCreatedAt() {
        return createdAt;
    }

    @Override
    public String toString() {
        return String.format("[%s] %s (%s) | %s %s | By: %s (%s) | Purpose: %s | Status: %s",
                reservationId, facilityName, facilityId, date, timeSlot,
                requesterName, requesterId, purpose, status);
    }
}
