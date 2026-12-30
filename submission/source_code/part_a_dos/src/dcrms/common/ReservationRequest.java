package dcrms.common;

import java.io.Serializable;

/**
 * Serializable request object sent from client to server for booking a campus facility.
 */
public class ReservationRequest implements Serializable {
    private static final long serialVersionUID = 1L;

    private final String facilityId;
    private final String requesterId;
    private final String requesterName;
    private final String date;
    private final String timeSlot;
    private final String purpose;

    public ReservationRequest(String facilityId, String requesterId, String requesterName,
                              String date, String timeSlot, String purpose) {
        this.facilityId = facilityId;
        this.requesterId = requesterId;
        this.requesterName = requesterName;
        this.date = date;
        this.timeSlot = timeSlot;
        this.purpose = purpose;
    }

    public String getFacilityId() {
        return facilityId;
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

    @Override
    public String toString() {
        return String.format("ReservationRequest{facility='%s', requester='%s (%s)', date='%s', slot='%s', purpose='%s'}",
                facilityId, requesterName, requesterId, date, timeSlot, purpose);
    }
}
