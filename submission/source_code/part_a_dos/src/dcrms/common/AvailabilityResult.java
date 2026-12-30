package dcrms.common;

import java.io.Serializable;

/**
 * Serializable response returned when querying facility slot availability.
 */
public class AvailabilityResult implements Serializable {
    private static final long serialVersionUID = 1L;

    private final boolean validFacility;
    private final boolean available;
    private final String facilityId;
    private final String facilityName;
    private final String date;
    private final String timeSlot;
    private final String message;

    public AvailabilityResult(boolean validFacility, boolean available, String facilityId,
                              String facilityName, String date, String timeSlot, String message) {
        this.validFacility = validFacility;
        this.available = available;
        this.facilityId = facilityId;
        this.facilityName = facilityName;
        this.date = date;
        this.timeSlot = timeSlot;
        this.message = message;
    }

    public boolean isValidFacility() {
        return validFacility;
    }

    public boolean isAvailable() {
        return available;
    }

    public String getFacilityId() {
        return facilityId;
    }

    public String getFacilityName() {
        return facilityName;
    }

    public String getDate() {
        return date;
    }

    public String getTimeSlot() {
        return timeSlot;
    }

    public String getMessage() {
        return message;
    }

    @Override
    public String toString() {
        return String.format("AvailabilityResult{facility=%s (%s), date=%s, slot=%s, available=%s, message='%s'}",
                facilityId, facilityName, date, timeSlot, available, message);
    }
}
