package dcrms.server;

import dcrms.common.AvailabilityResult;
import dcrms.common.Facility;
import dcrms.common.FacilityReservationService;
import dcrms.common.ReservationRecord;
import dcrms.common.ReservationRequest;
import dcrms.common.ReservationResponse;

import java.rmi.RemoteException;
import java.rmi.server.UnicastRemoteObject;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Remote object implementation for the Distributed Facility Reservation Application (DOS).
 * Extends UnicastRemoteObject so Java RMI exports a remote stub accessible over JRMP.
 */
public class FacilityServiceImpl extends UnicastRemoteObject implements FacilityReservationService {
    private static final long serialVersionUID = 1L;

    private final Map<String, Facility> facilities = new LinkedHashMap<>();
    private final Map<String, ReservationRecord> reservations = new ConcurrentHashMap<>();
    private final AtomicInteger sequence = new AtomicInteger(1000);
    private final Object bookingLock = new Object();

    public FacilityServiceImpl() throws RemoteException {
        super();
        seedFacilities();
        seedInitialReservation();
    }

    private void seedFacilities() {
        registerFacility(new Facility("LAB-101", "Distributed Systems Lab", "Computer Lab", "Block A, Level 1", 40));
        registerFacility(new Facility("HALL-201", "Main Lecture Hall A", "Lecture Hall", "Block B, Level 2", 180));
        registerFacility(new Facility("SEM-302", "Collaborative Seminar Room", "Seminar Room", "Block C, Level 3", 30));
        registerFacility(new Facility("EQP-401", "Campus GPU Research Cluster", "Computing Equipment", "Data Center, Level 4", 8));
        registerFacility(new Facility("STD-105", "Digital Media Studio", "Media Facility", "Library Annex, Level 1", 12));
    }

    private void registerFacility(Facility facility) {
        facilities.put(facility.getFacilityId(), facility);
    }

    private void seedInitialReservation() {
        String id = "RES-" + sequence.incrementAndGet();
        reservations.put(id, new ReservationRecord(
                id, "HALL-201", "Main Lecture Hall A",
                "STAFF-01", "Dr. Amina Rahman",
                "2026-12-31", "09:00-11:00",
                "KK34302 Distributed Systems Briefing",
                "CONFIRMED", Instant.now().toString()
        ));
    }

    @Override
    public List<Facility> listFacilities() throws RemoteException {
        log("listFacilities() invoked");
        return new ArrayList<>(facilities.values());
    }

    @Override
    public AvailabilityResult checkAvailability(String facilityId, String date, String timeSlot)
            throws RemoteException {
        String normalizedId = normalize(facilityId).toUpperCase();
        String normalizedDate = normalize(date);
        String normalizedSlot = normalize(timeSlot);
        log(String.format("checkAvailability(facilityId=%s, date=%s, slot=%s)",
                normalizedId, normalizedDate, normalizedSlot));

        if (normalizedId.isEmpty() || normalizedDate.isEmpty() || normalizedSlot.isEmpty()) {
            return new AvailabilityResult(false, false, normalizedId, "N/A",
                    normalizedDate, normalizedSlot,
                    "Facility ID, date, and time slot must all be non-empty.");
        }

        Facility facility = facilities.get(normalizedId);
        if (facility == null) {
            return new AvailabilityResult(false, false, normalizedId, "Unknown",
                    normalizedDate, normalizedSlot,
                    "Facility ID '" + normalizedId + "' was not found.");
        }

        synchronized (bookingLock) {
            boolean conflict = hasConfirmedConflict(normalizedId, normalizedDate, normalizedSlot);
            String msg = conflict
                    ? "Slot is already reserved."
                    : "Facility is available for the requested slot.";
            return new AvailabilityResult(true, !conflict, facility.getFacilityId(),
                    facility.getName(), normalizedDate, normalizedSlot, msg);
        }
    }

    @Override
    public ReservationResponse submitReservation(ReservationRequest request) throws RemoteException {
        if (request == null) {
            log("submitReservation() rejected: null request");
            return new ReservationResponse(false, "ReservationRequest cannot be null.", null);
        }

        String facilityId = normalize(request.getFacilityId()).toUpperCase();
        String requesterId = normalize(request.getRequesterId());
        String requesterName = normalize(request.getRequesterName());
        String date = normalize(request.getDate());
        String timeSlot = normalize(request.getTimeSlot());
        String purpose = normalize(request.getPurpose());

        log("submitReservation() received serialized object: " + request);

        if (facilityId.isEmpty() || requesterId.isEmpty() || requesterName.isEmpty()
                || date.isEmpty() || timeSlot.isEmpty() || purpose.isEmpty()) {
            return new ReservationResponse(false,
                    "All reservation fields (facilityId, requesterId, requesterName, date, timeSlot, purpose) are required.",
                    null);
        }

        Facility facility = facilities.get(facilityId);
        if (facility == null) {
            return new ReservationResponse(false,
                    "Unknown facility ID: " + facilityId, null);
        }

        synchronized (bookingLock) {
            if (hasConfirmedConflict(facilityId, date, timeSlot)) {
                return new ReservationResponse(false,
                        String.format("Conflict: %s is already booked on %s for slot %s.",
                                facilityId, date, timeSlot),
                        null);
            }

            String reservationId = "RES-" + sequence.incrementAndGet();
            ReservationRecord record = new ReservationRecord(
                    reservationId,
                    facility.getFacilityId(),
                    facility.getName(),
                    requesterId,
                    requesterName,
                    date,
                    timeSlot,
                    purpose,
                    "CONFIRMED",
                    Instant.now().toString()
            );
            reservations.put(reservationId, record);
            log("Reservation confirmed: " + reservationId);
            return new ReservationResponse(true, "Reservation confirmed successfully.", record);
        }
    }

    @Override
    public List<ReservationRecord> getReservations(String requesterId) throws RemoteException {
        String filter = normalize(requesterId);
        log("getReservations(requesterId=" + (filter.isEmpty() ? "ALL" : filter) + ")");

        List<ReservationRecord> result = new ArrayList<>();
        synchronized (bookingLock) {
            for (ReservationRecord rec : reservations.values()) {
                if (filter.isEmpty() || rec.getRequesterId().equalsIgnoreCase(filter)) {
                    result.add(rec);
                }
            }
        }
        return result;
    }

    @Override
    public ReservationResponse cancelReservation(String reservationId, String requesterId)
            throws RemoteException {
        String resId = normalize(reservationId).toUpperCase();
        String reqId = normalize(requesterId);
        log(String.format("cancelReservation(reservationId=%s, requesterId=%s)", resId, reqId));

        if (resId.isEmpty() || reqId.isEmpty()) {
            return new ReservationResponse(false, "Reservation ID and Requester ID are required.", null);
        }

        synchronized (bookingLock) {
            ReservationRecord record = reservations.get(resId);
            if (record == null) {
                return new ReservationResponse(false, "Reservation '" + resId + "' not found.", null);
            }
            if (!record.getRequesterId().equalsIgnoreCase(reqId)) {
                return new ReservationResponse(false,
                        "Permission denied: reservation belongs to another requester.", null);
            }
            if ("CANCELLED".equalsIgnoreCase(record.getStatus())) {
                return new ReservationResponse(false, "Reservation is already cancelled.", record);
            }
            record.setStatus("CANCELLED");
            return new ReservationResponse(true, "Reservation cancelled successfully.", record);
        }
    }

    @Override
    public String ping() throws RemoteException {
        return "DCRMS-RMI-OK@" + Instant.now();
    }

    private boolean hasConfirmedConflict(String facilityId, String date, String timeSlot) {
        for (ReservationRecord rec : reservations.values()) {
            if ("CONFIRMED".equalsIgnoreCase(rec.getStatus())
                    && rec.getFacilityId().equalsIgnoreCase(facilityId)
                    && rec.getDate().equals(date)
                    && rec.getTimeSlot().equalsIgnoreCase(timeSlot)) {
                return true;
            }
        }
        return false;
    }

    private String normalize(String value) {
        return value == null ? "" : value.trim();
    }

    private void log(String message) {
        System.out.println("[DOS-Server][" + Instant.now() + "] " + message);
    }
}
