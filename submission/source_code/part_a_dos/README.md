# Part A: Distributed Object System (DOS) — Java RMI

## Overview
A Distributed Facility Reservation Application implemented using **Java RMI (Remote Method Invocation)** over JRMP.
Remote clients invoke methods on a server-side `FacilityReservationService` object and exchange `Serializable` Java domain objects (`Facility`, `AvailabilityResult`, `ReservationRequest`, `ReservationRecord`, `ReservationResponse`).

## Why Java RMI?
- Native JDK support (`java.rmi.*`) without external IDL compilers or code-gen pipelines.
- True object-oriented RPC semantics with transparent stub/skeleton marshaling and `Serializable` object transfer.
- Explicit `RemoteException`, `ConnectException`, and `NotBoundException` hierarchy for clean fault-handling demonstrations.

## Compile & Run

```powershell
# Compile
javac -d out src\dcrms\common\*.java src\dcrms\server\*.java src\dcrms\client\*.java

# Start Server (default 127.0.0.1:1099)
java -cp out dcrms.server.FacilityServer --host 127.0.0.1 --port 1099

# Run Automated Demo Client
java -cp out dcrms.client.FacilityClient --host 127.0.0.1 --port 1099 --demo

# Run Interactive Client
java -cp out dcrms.client.FacilityClient --host 127.0.0.1 --port 1099

# Test Error Handling (when server is stopped)
java -cp out dcrms.client.FacilityClient --host 127.0.0.1 --port 1099 --demo
```
