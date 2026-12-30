package dcrms.common;

import java.rmi.Remote;
import java.rmi.RemoteException;
import java.util.List;

/**
 * Remote interface for the Distributed Campus Resource Management System (DOS).
 * Exposed over Java RMI to allow remote clients to query facilities and manage reservations.
 */
public interface FacilityReservationService extends Remote {

    String SERVICE_NAME = "DCRMSFacilityService";

    /**
     * Lists all campus facilities managed by the distributed object server.
     */
    List<Facility> listFacilities() throws RemoteException;

    /**
     * Checks whether a given facility is available on a specific date and time slot.
     */
    AvailabilityResult checkAvailability(String facilityId, String date, String timeSlot)
            throws RemoteException;

    /**
     * Submits a serialized reservation request and returns the confirmation or rejection.
     */
    ReservationResponse submitReservation(ReservationRequest request)
            throws RemoteException;

    /**
     * Retrieves reservations. If requesterId is null/blank, returns all active/past reservations.
     */
    List<ReservationRecord> getReservations(String requesterId)
            throws RemoteException;

    /**
     * Cancels an existing reservation owned by the specified requester.
     */
    ReservationResponse cancelReservation(String reservationId, String requesterId)
            throws RemoteException;

    /**
     * Lightweight health/connectivity check for benchmarking and liveness verification.
     */
    String ping() throws RemoteException;
}
