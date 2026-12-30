package dcrms.common;

import java.io.Serializable;

/**
 * Serializable domain object representing a shared campus facility.
 */
public class Facility implements Serializable {
    private static final long serialVersionUID = 1L;

    private final String facilityId;
    private final String name;
    private final String category;
    private final String location;
    private final int capacity;

    public Facility(String facilityId, String name, String category, String location, int capacity) {
        this.facilityId = facilityId;
        this.name = name;
        this.category = category;
        this.location = location;
        this.capacity = capacity;
    }

    public String getFacilityId() {
        return facilityId;
    }

    public String getName() {
        return name;
    }

    public String getCategory() {
        return category;
    }

    public String getLocation() {
        return location;
    }

    public int getCapacity() {
        return capacity;
    }

    @Override
    public String toString() {
        return String.format("[%s] %s (%s) | Location: %s | Capacity: %d",
                facilityId, name, category, location, capacity);
    }
}
